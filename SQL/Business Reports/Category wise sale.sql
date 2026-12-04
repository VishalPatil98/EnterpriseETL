DECLARE @RunID BIGINT = {RUN_ID};

SELECT 
	V.Category,
	COUNT( DISTINCT V.TransactionID) AS TotalTransactions,
	SUM(V.Quantity) AS TotalQuantitySold,
	SUM(V.SalesAmount) AS TotalSalesRevenue,
	AVG(V.SalesAmount) AS AverageSaleAmount
FROM stg.SalesValidated V
INNER JOIN stg.SalesRaw R
	ON V.RawID = R.RawID
WHERE R.RunID = @RunID
GROUP BY 
	V.Category
ORDER BY 
TotalSalesRevenue DESC