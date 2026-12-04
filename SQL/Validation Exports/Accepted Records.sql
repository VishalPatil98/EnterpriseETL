SELECT
    V.TransactionID,
    V.TransactionLineID,
    V.TransactionDate,
    V.BranchID,
    V.CustomerID,
    V.CustomerName,
    V.City,
    V.ProductID,
    V.ProductName,
    V.Category,
    V.Quantity,
    V.UnitPrice,
    V.SalesAmount,
    V.SourceModifiedDate,
    CAST('' AS VARCHAR(1000)) AS RejectionReason
FROM stg.SalesValidated AS V
INNER JOIN stg.SalesRaw AS R
    ON V.RawID = R.RawID
WHERE R.RunID = {RUN_ID}
ORDER BY V.BranchID, V.TransactionDate;