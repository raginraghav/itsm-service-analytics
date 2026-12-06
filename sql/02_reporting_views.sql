-- Reporting views used for quick checks and for validating Power BI numbers.

-- Monthly service health by service line
CREATE OR ALTER VIEW itsm.vw_monthly_service_health AS
SELECT
    d.[year],
    d.month_no,
    d.[month],
    s.service_line,
    COUNT(*)                                                    AS tickets_opened,
    SUM(CASE WHEN f.status = 'Closed' THEN 1 ELSE 0 END)        AS tickets_closed,
    AVG(CAST(f.response_sla_met AS FLOAT))                      AS response_sla_pct,
    AVG(CAST(f.resolution_sla_met AS FLOAT))                    AS resolution_sla_pct,
    AVG(f.resolution_hours)                                     AS avg_resolution_hours,
    AVG(CAST(f.reopened AS FLOAT))                              AS reopen_rate,
    AVG(CAST(f.csat_score AS FLOAT))                            AS avg_csat
FROM itsm.fact_ticket f
JOIN itsm.dim_date    d ON d.date_key    = f.opened_date_key
JOIN itsm.dim_service s ON s.service_key = f.service_key
GROUP BY d.[year], d.month_no, d.[month], s.service_line;
GO

-- Open backlog with age bands
CREATE OR ALTER VIEW itsm.vw_open_backlog AS
SELECT
    f.ticket_id,
    f.opened_at,
    p.priority,
    s.service,
    g.assignment_group,
    g.region,
    f.status,
    DATEDIFF(DAY, f.opened_at, SYSDATETIME()) AS age_days,
    CASE
        WHEN DATEDIFF(DAY, f.opened_at, SYSDATETIME()) <= 2  THEN '0-2 days'
        WHEN DATEDIFF(DAY, f.opened_at, SYSDATETIME()) <= 7  THEN '3-7 days'
        WHEN DATEDIFF(DAY, f.opened_at, SYSDATETIME()) <= 30 THEN '8-30 days'
        ELSE '30+ days'
    END AS age_band
FROM itsm.fact_ticket f
JOIN itsm.dim_priority         p ON p.priority_key = f.priority_key
JOIN itsm.dim_service          s ON s.service_key  = f.service_key
JOIN itsm.dim_assignment_group g ON g.group_key    = f.group_key
WHERE f.status <> 'Closed';
GO

-- Where reassignments hurt: SLA and CSAT by number of hand-offs
CREATE OR ALTER VIEW itsm.vw_reassignment_impact AS
SELECT
    f.reassignment_count,
    COUNT(*)                                  AS tickets,
    AVG(CAST(f.resolution_sla_met AS FLOAT))  AS resolution_sla_pct,
    AVG(f.resolution_hours)                   AS avg_resolution_hours,
    AVG(CAST(f.csat_score AS FLOAT))          AS avg_csat
FROM itsm.fact_ticket f
WHERE f.status = 'Closed'
GROUP BY f.reassignment_count;
GO
