SELECT
    R.TransactionID,
    R.TransactionLineID,
    R.TransactionDate,
    R.BranchID,
    R.CustomerID,
    R.CustomerName,
    R.City,
    R.ProductID,
    R.ProductName,
    R.Category,
    R.Quantity,
    R.UnitPrice,
    R.SalesAmount,
    R.SourceModifiedDate,
    X.RejectionReason
FROM stg.SalesRejected AS X
INNER JOIN stg.SalesRaw AS R
    ON X.RawID = R.RawID
WHERE R.RunID = {RUN_ID}
ORDER BY R.BranchID, R.TransactionDate;
