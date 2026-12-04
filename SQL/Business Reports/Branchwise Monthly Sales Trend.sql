DECLARE @RunID BIGINT = {RUN_ID};

WITH MonthlySale AS 
(
	SELECT
		V.BranchID,
		DATEPART(YEAR, V.TransactionDate) as SalesYear,
		MONTH(V.TransactionDate) AS MonthNumber,
		DATENAME(MONTH,V.TransactionDate) as SalesMonth,
		COUNT(DISTINCT V.TransactionID) AS TotalTransactions,
		SUM(V.Quantity) AS TotalQuantitySold,
		SUM(V.SalesAmount) AS TotalSalesRevenue
	FROM STG.SalesValidated V
	INNER JOIN stg.SalesRaw R
			ON V.BranchID = R.BranchID
			AND V.RawID = R.RawID
			AND R.RunID = @RunID
	GROUP BY 
		V.BranchID, 
		DATEPART(YEAR, V.TransactionDate), 
		MONTH(V.TransactionDate),
		DATENAME(MONTH,V.TransactionDate)
),
SalesComparison AS
(
	SELECT 
		BranchID,
		SalesYear,
		MonthNumber,
		SalesMonth,
		TotalTransactions,
		TotalQuantitySold,
		TotalSalesRevenue,
		LAG(TotalSalesRevenue) OVER (PARTITION BY BranchID ORDER BY SalesYear, MonthNumber) AS PrevMonthSale
	FROM MonthlySale
)
SELECT 
		BranchID,
		SalesYear,
		SalesMonth,
		TotalTransactions,
		TotalQuantitySold,
		TotalSalesRevenue,
		PrevMonthSale,
		(TotalSalesRevenue - PrevMonthSale) AS RevenueDifference,
		CAST((TotalSalesRevenue - PrevMonthSale) * 100.0 /  NULLIF(PrevMonthSale,0) AS DECIMAL(10,2)) AS RevenueGrowthPercentage
FROM SalesComparison
ORDER BY
    BranchID,
    SalesYear,
    MonthNumber;