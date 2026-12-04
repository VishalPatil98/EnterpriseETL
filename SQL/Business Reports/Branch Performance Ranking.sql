DECLARE @RunID BIGINT = {RUN_ID};

WITH BranchSales AS
(
    SELECT
        V.BranchID,
        COUNT(DISTINCT V.TransactionID) AS TotalTransactions,
        SUM(V.Quantity) AS TotalQuantitySold,
        SUM(V.SalesAmount) AS TotalSalesRevenue
    FROM STG.SalesValidated V
    INNER JOIN STG.SalesRaw R
        ON V.RawID = R.RawID
        AND R.RunID = @RunID
    GROUP BY
        V.BranchID
)
SELECT
    BranchID,
    TotalTransactions,
    TotalQuantitySold,
    TotalSalesRevenue,
    DENSE_RANK() OVER (ORDER BY TotalSalesRevenue DESC) AS RevenueRank
FROM BranchSales
ORDER BY
    RevenueRank,
    BranchID;
