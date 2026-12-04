DECLARE @RunID BIGINT = {RUN_ID};

WITH DailySales AS
(
    SELECT
        V.BranchID,
        CAST(V.TransactionDate AS DATE) AS SalesDate,
        COUNT(DISTINCT V.TransactionID) AS TotalTransactions,
        SUM(V.Quantity) AS TotalQuantitySold,
        SUM(V.SalesAmount) AS TotalSalesRevenue
    FROM STG.SalesValidated V
    INNER JOIN STG.SalesRaw R
        ON V.RawID = R.RawID
        AND R.RunID = @RunID
    GROUP BY
        V.BranchID,
        CAST(V.TransactionDate AS DATE)
),
SalesComparison AS
(
    SELECT
        BranchID,
        SalesDate,
        TotalTransactions,
        TotalQuantitySold,
        TotalSalesRevenue,
        LAG(TotalSalesRevenue) OVER
        (
            PARTITION BY BranchID
            ORDER BY SalesDate
        ) AS PreviousDaySales
    FROM DailySales
)
SELECT
    BranchID,
    SalesDate,
    TotalTransactions,
    TotalQuantitySold,
    TotalSalesRevenue,
    PreviousDaySales,
    TotalSalesRevenue - PreviousDaySales AS RevenueDifference,
    CAST(
        (TotalSalesRevenue - PreviousDaySales) * 100.0
        / NULLIF(PreviousDaySales, 0)
        AS DECIMAL(10,2)
    ) AS RevenueGrowthPercentage
FROM SalesComparison
ORDER BY
    BranchID,
    SalesDate;
