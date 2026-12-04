DECLARE @RunID BIGINT = {RUN_ID};

SELECT 
	RunID,
	ProcessName,
	StartTime,
	EndTime,
	DATEDIFF(SECOND, StartTime,EndTime) AS TotalExecutionTIme,
	TotalFiles,
	TotalRecords,
	AcceptedRecords,
	RejectedRecords,
	CAST(AcceptedRecords * 100.0 / NULLIF(TotalRecords, 0) AS DECIMAL(10,2)) AS AcceptedPercentage,
	CAST(RejectedRecords * 100.0 / NULLIF(TotalRecords, 0) AS DECIMAL(10,2)) AS RejectedPercentage,
	RunStatus,
	ErrorMessage
FROM dbo.ETLRunAudit 
WHERE RunID = @RunID



