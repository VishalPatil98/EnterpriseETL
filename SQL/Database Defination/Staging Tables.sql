
USE EnterpriseETLDB;
GO

-- 1. Raw source records
CREATE TABLE stg.SalesRaw
(
    RawID BIGINT IDENTITY(1,1) PRIMARY KEY,
    RunID BIGINT NULL,
    BatchID BIGINT NULL,

    TransactionID VARCHAR(50),
    TransactionLineID INT,
    TransactionDate VARCHAR(50),
    BranchID VARCHAR(20),
    CustomerID VARCHAR(30),
    CustomerName VARCHAR(100),
    City VARCHAR(100),
    ProductID VARCHAR(30),
    ProductName VARCHAR(100),
    Category VARCHAR(50),
    Quantity INT NULL,
    UnitPrice DECIMAL(18,2) NULL,
    SalesAmount DECIMAL(18,2) NULL,
    SourceModifiedDate DATETIME2 NULL,

    LoadedAt DATETIME2 DEFAULT SYSDATETIME()
);
GO


-- 2. Validated sales records
CREATE TABLE stg.SalesValidated
(
    ValidatedID BIGINT IDENTITY(1,1) PRIMARY KEY,
    RawID BIGINT NOT NULL,

    TransactionID VARCHAR(50) NOT NULL,
    TransactionLineID INT NOT NULL,
    TransactionDate DATE NOT NULL,
    BranchID VARCHAR(20) NOT NULL,
    CustomerID VARCHAR(30) NOT NULL,
    CustomerName VARCHAR(100),
    City VARCHAR(100),
    ProductID VARCHAR(30) NOT NULL,
    ProductName VARCHAR(100),
    Category VARCHAR(50),
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(18,2) NOT NULL,
    SalesAmount DECIMAL(18,2) NOT NULL,
    SourceModifiedDate DATETIME2 NULL,

    LoadedAt DATETIME2 DEFAULT SYSDATETIME(),

    CONSTRAINT FK_SalesValidated_Raw
        FOREIGN KEY (RawID) REFERENCES stg.SalesRaw(RawID),

    CONSTRAINT UQ_SalesValidated_Transaction
        UNIQUE (TransactionID, TransactionLineID)
);
GO


-- 3. Rejected sales records
CREATE TABLE stg.SalesRejected
(
    RejectedID BIGINT IDENTITY(1,1) PRIMARY KEY,
    RawID BIGINT NOT NULL,

    TransactionID VARCHAR(50),
    TransactionLineID INT,
    CustomerID VARCHAR(30),
    Quantity INT NULL,
    SalesAmount DECIMAL(18,2) NULL,

    RejectionReason VARCHAR(1000) NOT NULL,
    RejectedAt DATETIME2 DEFAULT SYSDATETIME(),

    CONSTRAINT FK_SalesRejected_Raw
        FOREIGN KEY (RawID) REFERENCES stg.SalesRaw(RawID)
);
GO


-- Indexes for common lookups
CREATE INDEX IX_SalesRaw_BatchID
ON stg.SalesRaw(BatchID);

CREATE INDEX IX_SalesValidated_BranchID
ON stg.SalesValidated(BranchID);

CREATE INDEX IX_SalesRejected_TransactionID
ON stg.SalesRejected(TransactionID);
GO
--------------------------------------------------------
ALTER TABLE stg.SalesRaw
ADD
    SourceFileName VARCHAR(255) NULL,
    SourceRowNumber INT NULL;
GO

CREATE UNIQUE INDEX UX_SalesRaw_SourceRow
ON stg.SalesRaw(SourceFileName, SourceRowNumber);
GO
------------------------------------------------------------------------