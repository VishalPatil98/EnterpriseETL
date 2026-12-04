CREATE OR ALTER PROCEDURE stg.usp_ValidateSalesData
    @RunID BIGINT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        /* =========================================
           STEP 1: CHECK RAW RECORDS
        ========================================= */

        DECLARE @TotalRaw BIGINT;
        DECLARE @AlreadyProcessed BIGINT;
        DECLARE @Accepted BIGINT;
        DECLARE @Rejected BIGINT;

        SELECT @TotalRaw = COUNT_BIG(*)
        FROM stg.SalesRaw
        WHERE RunID = @RunID;

        IF @TotalRaw = 0
            THROW 50001, 'No raw records found for this RunID.', 1;


        /* =========================================
           STEP 2: CHECK PREVIOUS VALIDATION
        ========================================= */

        SELECT @AlreadyProcessed = COUNT_BIG(*)
        FROM stg.SalesRaw R
        WHERE R.RunID = @RunID
          AND
          (
              EXISTS
              (
                  SELECT 1
                  FROM stg.SalesValidated V
                  WHERE V.RawID = R.RawID
              )
              OR
              EXISTS
              (
                  SELECT 1
                  FROM stg.SalesRejected X
                  WHERE X.RawID = R.RawID
              )
          );

        -- Return existing results if already processed
        IF @AlreadyProcessed = @TotalRaw
        BEGIN
            SELECT @Accepted = COUNT_BIG(*)
            FROM stg.SalesRaw R
            WHERE R.RunID = @RunID
              AND EXISTS
              (
                  SELECT 1
                  FROM stg.SalesValidated V
                  WHERE V.RawID = R.RawID
              );

            SELECT @Rejected = COUNT_BIG(*)
            FROM stg.SalesRaw R
            WHERE R.RunID = @RunID
              AND EXISTS
              (
                  SELECT 1
                  FROM stg.SalesRejected X
                  WHERE X.RawID = R.RawID
              );

            IF @Accepted + @Rejected <> @TotalRaw
                THROW 50002, 'Inconsistent validation results for this RunID.', 1;

            COMMIT TRANSACTION;

            SELECT
                @RunID AS RunID,
                @TotalRaw AS TotalProcessed,
                @Accepted AS AcceptedRecords,
                @Rejected AS RejectedRecords;

            RETURN;
        END;

        -- Stop if partially processed
        IF @AlreadyProcessed > 0
            THROW 50003, 'Partial validation detected. Manual investigation required.', 1;


        /* =========================================
           STEP 3: IDENTIFY DUPLICATE TRANSACTIONS
        ========================================= */

        ;WITH RankedRecords AS
        (
            SELECT
                *,
                TRY_CONVERT(DATE, TransactionDate) AS ConvertedDate,
                ROW_NUMBER() OVER
                (
                    PARTITION BY BranchID, TransactionID, TransactionLineID
                    ORDER BY RawID
                ) AS DuplicateRank
            FROM stg.SalesRaw
            WHERE RunID = @RunID
        ),

        ClassifiedRecords AS
        (
            SELECT
                *,
                CONCAT(
                    CASE
                        WHEN CustomerName IS NULL
                            OR LTRIM(RTRIM(CustomerName)) = ''
                        THEN 'Missing CustomerName; '
                        ELSE ''
                    END,                        
                    CASE
                        WHEN ProductName IS NULL
                            OR LTRIM(RTRIM(ProductName)) = ''
                        THEN 'Missing ProductName; '
                        ELSE ''
                    END,                        
                    CASE
                        WHEN Category IS NULL
                            OR LTRIM(RTRIM(Category)) = ''
                        THEN 'Missing Category; '
                        ELSE ''
                    END,
                    CASE
                        WHEN TransactionID IS NULL
                          OR LTRIM(RTRIM(TransactionID)) = ''
                        THEN 'Missing TransactionID; '
                        ELSE ''
                    END,
                    CASE
                        WHEN TransactionLineID IS NULL
                        THEN 'Missing TransactionLineID; '
                        ELSE ''
                    END,
                    CASE
                        WHEN ConvertedDate IS NULL
                        THEN 'Invalid TransactionDate; '
                        ELSE ''
                    END,
                    CASE
                        WHEN BranchID IS NULL
                          OR LTRIM(RTRIM(BranchID)) = ''
                        THEN 'Missing BranchID; '
                        ELSE ''
                    END,
                    CASE
                        WHEN CustomerID IS NULL
                          OR LTRIM(RTRIM(CustomerID)) = ''
                        THEN 'Missing CustomerID; '
                        ELSE ''
                    END,
                    CASE
                        WHEN ProductID IS NULL
                          OR LTRIM(RTRIM(ProductID)) = ''
                        THEN 'Missing ProductID; '
                        ELSE ''
                    END,
                    CASE
                        WHEN Quantity IS NULL OR Quantity <= 0
                        THEN 'Invalid Quantity; '
                        ELSE ''
                    END,
                    CASE
                        WHEN UnitPrice IS NULL OR UnitPrice < 0
                        THEN 'Invalid UnitPrice; '
                        ELSE ''
                    END,
                    CASE
                        WHEN SalesAmount IS NULL
                          OR
                          (
                              Quantity > 0
                              AND UnitPrice IS NOT NULL
                              AND ABS(SalesAmount - (Quantity * UnitPrice)) > 0.01
                          )
                        THEN 'Incorrect SalesAmount; '
                        ELSE ''
                    END,
                    CASE
                        WHEN TransactionID IS NOT NULL
                          AND TransactionLineID IS NOT NULL
                          AND DuplicateRank > 1
                        THEN 'Duplicate Transaction; '
                        ELSE ''
                    END
                ) AS ReasonText
            FROM RankedRecords
        )

        /* =========================================
           STEP 4: CLASSIFY RECORDS
        ========================================= */

        SELECT
            *,
            CASE
                WHEN ReasonText = '' THEN NULL
                ELSE LEFT(ReasonText, LEN(ReasonText) - 2)
            END AS FinalRejectionReason
        INTO #ClassifiedRecords
        FROM ClassifiedRecords;


        /* =========================================
           STEP 5: INSERT ACCEPTED RECORDS
        ========================================= */

        INSERT INTO stg.SalesValidated
        (
            RawID,
            TransactionID,
            TransactionLineID,
            TransactionDate,
            BranchID,
            CustomerID,
            CustomerName,
            City,
            ProductID,
            ProductName,
            Category,
            Quantity,
            UnitPrice,
            SalesAmount,
            SourceModifiedDate,
            LoadedAt
        )
        SELECT
            RawID,
            TransactionID,
            TransactionLineID,
            ConvertedDate,
            BranchID,
            CustomerID,
            CustomerName,
            City,
            ProductID,
            ProductName,
            Category,
            Quantity,
            UnitPrice,
            SalesAmount,
            SourceModifiedDate,
            SYSDATETIME()
        FROM #ClassifiedRecords
        WHERE FinalRejectionReason IS NULL;


        /* =========================================
           STEP 6: INSERT REJECTED RECORDS
        ========================================= */

        INSERT INTO stg.SalesRejected
        (
            RawID,
            TransactionID,
            TransactionLineID,
            CustomerID,
            Quantity,
            SalesAmount,
            RejectionReason,
            RejectedAt
        )
        SELECT
            RawID,
            TransactionID,
            TransactionLineID,
            CustomerID,
            Quantity,
            SalesAmount,
            FinalRejectionReason,
            SYSDATETIME()
        FROM #ClassifiedRecords
        WHERE FinalRejectionReason IS NOT NULL;


        /* =========================================
           STEP 7: COMMIT TRANSACTION
        ========================================= */

        COMMIT TRANSACTION;


        /* =========================================
           STEP 8: RETURN EXECUTION SUMMARY
        ========================================= */

        SELECT
            @RunID AS RunID,
            COUNT(*) AS TotalProcessed,
            SUM(
                CASE
                    WHEN FinalRejectionReason IS NULL THEN 1
                    ELSE 0
                END
            ) AS AcceptedRecords,
            SUM(
                CASE
                    WHEN FinalRejectionReason IS NOT NULL THEN 1
                    ELSE 0
                END
            ) AS RejectedRecords
        FROM #ClassifiedRecords;

        DROP TABLE #ClassifiedRecords;

    END TRY

    BEGIN CATCH

        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;

    END CATCH
END;
