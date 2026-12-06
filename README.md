# ITSM Service Analytics

A reporting model and dashboard design for IT service management: how to structure ticket data, which KPIs to agree on, and how to lay out a dashboard that operations teams will actually open.

![Dashboard preview](docs/preview.png)

## The problem

Service desks collect a lot of ticket data but often argue about the numbers. Response and resolution SLAs are calculated differently by different teams, the backlog hides in "On Hold", and nobody can say clearly *why* targets are missed.

This project sets out one clean model, one set of KPI definitions and a dashboard layout that answers three questions:

1. Are we keeping our promises this month?
2. What needs attention today?
3. Why are SLAs being missed?

## The approach

```mermaid
flowchart LR
    A[ITSM tool export] --> B[Fabric Lakehouse / SQL]
    B --> C[Star schema]
    C --> D[Power BI semantic model]
    D --> E[Service overview]
    D --> F[Backlog & flow]
    D --> G[Root causes]
```

- **Star schema** with one ticket fact and four dimensions (date, service, assignment group, priority)
- **SLA targets live in the priority dimension**, so a change in policy is a data change, not a DAX change
- **Medians and P90s next to averages**, because resolution times have a long tail
- **Reassignment count as a first-class field**: in the sample data, each hand-off pulls resolution SLA down by roughly ten points
- **Row-level security by region** so India and Malaysia leads land on their own groups

## What's in this repo

| Folder | Contents |
|---|---|
| [`data/`](data) | Synthetic dataset (5,000 tickets, 2025) and the Python script that generates it |
| [`sql/`](sql) | T-SQL to create the star schema and reporting views |
| [`dax/`](dax) | Core DAX measures: volume, SLA, speed, quality, CSAT |
| [`docs/`](docs) | [KPI definitions](docs/kpi-definitions.md) and [dashboard design](docs/dashboard-design.md) |
| [`scripts/`](scripts) | Script that renders the preview image above |

## Data model

| Table | Grain | Key fields |
|---|---|---|
| `fact_ticket` | One row per ticket | opened / resolved time, SLA flags, reassignments, reopen, FCR, CSAT |
| `dim_date` | One row per day | year, quarter, month, ISO week, working day |
| `dim_service` | One row per service | service, service line |
| `dim_assignment_group` | One row per group | region, support tier |
| `dim_priority` | One row per priority | response and resolution SLA hours |

## How to use it

1. Clone the repo
2. Optional: regenerate the data with `python data/generate_data.py --tickets 20000`
3. In Power BI Desktop, load the CSVs from `data/`
4. Create relationships from `fact_ticket` to each dimension (many-to-one, single direction). Mark `dim_date` as the date table.
5. Add the measures from `dax/measures.dax`
6. Build the pages described in `docs/dashboard-design.md`

To use a database instead, run the scripts in `sql/` and load the CSVs into those tables.

## What it shows

The sample data is designed to tell a realistic story. Demand is steady and response times are healthy, but resolution SLA sits below target all year. The root-cause page points to routing: tickets that are handed between groups miss SLA far more often and score lower on satisfaction. The fix is better first-time assignment, not more people.

---
*All data in this repository is synthetic. No client or employer data is included.*
