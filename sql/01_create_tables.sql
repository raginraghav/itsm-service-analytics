-- ITSM Service Analytics: star schema
-- Target: SQL Server / Azure SQL / Fabric Warehouse (T-SQL)

CREATE SCHEMA itsm;
GO

CREATE TABLE itsm.dim_date (
    date_key        INT          NOT NULL PRIMARY KEY,   -- yyyymmdd
    [date]          DATE         NOT NULL,
    [year]          SMALLINT     NOT NULL,
    [quarter]       CHAR(2)      NOT NULL,
    month_no        TINYINT      NOT NULL,
    [month]         CHAR(3)      NOT NULL,
    iso_week        TINYINT      NOT NULL,
    weekday         CHAR(3)      NOT NULL,
    is_working_day  BIT          NOT NULL
);

CREATE TABLE itsm.dim_service (
    service_key     VARCHAR(10)  NOT NULL PRIMARY KEY,
    service         VARCHAR(60)  NOT NULL,
    service_line    VARCHAR(40)  NOT NULL
);

CREATE TABLE itsm.dim_assignment_group (
    group_key        VARCHAR(10) NOT NULL PRIMARY KEY,
    assignment_group VARCHAR(60) NOT NULL,
    region           VARCHAR(30) NOT NULL,
    support_tier     TINYINT     NOT NULL
);

CREATE TABLE itsm.dim_priority (
    priority_key          CHAR(2)       NOT NULL PRIMARY KEY,
    priority              VARCHAR(20)   NOT NULL,
    response_sla_hours    DECIMAL(6,2)  NOT NULL,
    resolution_sla_hours  DECIMAL(6,2)  NOT NULL
);

CREATE TABLE itsm.fact_ticket (
    ticket_id                 VARCHAR(12)   NOT NULL PRIMARY KEY,
    opened_date_key           INT           NOT NULL REFERENCES itsm.dim_date(date_key),
    opened_at                 DATETIME2(0)  NOT NULL,
    resolved_at               DATETIME2(0)  NULL,
    service_key               VARCHAR(10)   NOT NULL REFERENCES itsm.dim_service(service_key),
    group_key                 VARCHAR(10)   NOT NULL REFERENCES itsm.dim_assignment_group(group_key),
    priority_key              CHAR(2)       NOT NULL REFERENCES itsm.dim_priority(priority_key),
    ticket_type               VARCHAR(20)   NOT NULL,
    channel                   VARCHAR(10)   NOT NULL,
    status                    VARCHAR(15)   NOT NULL,
    response_hours            DECIMAL(8,2)  NOT NULL,
    resolution_hours          DECIMAL(8,2)  NULL,
    response_sla_met          BIT           NOT NULL,
    resolution_sla_met        BIT           NULL,
    reassignment_count        TINYINT       NOT NULL,
    reopened                  BIT           NOT NULL,
    first_contact_resolution  BIT           NOT NULL,
    csat_score                TINYINT       NULL
);
