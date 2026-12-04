
CREATE TABLE dbo.ETLRunAudit
(
    AuditID BIGINT IDENTITY(1,1) PRIMARY KEY,

    RunID BIGINT NOT NULL UNIQUE,

    ProcessName VARCHAR(100) NOT NULL,

    StartTime DATETIME2 NOT NULL,

    EndTime DATETIME2 NULL,

    TotalFiles INT DEFAULT 0,

    TotalRecords BIGINT DEFAULT 0,

    AcceptedRecords BIGINT DEFAULT 0,

    RejectedRecords BIGINT DEFAULT 0,

    RunStatus VARCHAR(20) NOT NULL,

    ErrorMessage VARCHAR(MAX) NULL,

    CreatedAt DATETIME2 NOT NULL
        DEFAULT SYSDATETIME()
);
