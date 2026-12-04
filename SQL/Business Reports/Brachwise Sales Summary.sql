DECLARE @RunID BIGINT = {RUN_ID};

SELECT
    V.BranchID,
    COUNT(DISTINCT V.TransactionID) AS TotalTransactions,
    SUM(V.Quantity) AS TotalQuantitySold,
    SUM(V.SalesAmount) AS TotalSalesRevenue,
    AVG(V.SalesAmount) AS AverageSalesAmount
FROM stg.SalesValidated V
INNER JOIN stg.SalesRaw R
    ON V.RawID = R.RawID
WHERE R.RunID = @RunID
GROUP BY V.BranchID
ORDER BY TotalSalesRevenue DESC;
