DECLARE @RunID BIGINT = {RUN_ID};

SELECT TOP 10
	V.ProductID,
	V.ProductName,
	V.Category,
	SUM(V.Quantity) AS TotalQuantitySold,
	SUM(V.SalesAmount) AS TotalSalesRevenue,
	AVG(V.SalesAmount) AS AverageSaleAmount
FROM stg.SalesValidated V
INNER JOIN stg.SalesRaw R
	ON V.RawID = R.RawID
WHERE R.RunID = @RunID
GROUP BY 
	V.ProductID,
	V.ProductName,
	V.Category
ORDER BY 
TotalSalesRevenue DESC