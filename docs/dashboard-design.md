# Dashboard design

Three pages, each built for a different person and a different question.

## Page 1: Service overview (for the service delivery head)

*Question: are we keeping our promises this month, and where are we not?*

- KPI cards across the top: Tickets Opened (with MoM %), Open Backlog, Response SLA %, Resolution SLA %, Avg CSAT
- Line chart: Resolution SLA % by month against an 85% target line
- Matrix: service line × priority, coloured with `SLA Status Colour`
- Slicers: period, region, service line

## Page 2: Backlog and flow (for team leads)

*Question: what needs attention today?*

- Bar chart: open backlog by age band, split by priority
- Table: oldest 20 open tickets with group and status, sorted by age
- Column chart: opened vs closed by week, to show whether the backlog is growing

## Page 3: Root causes (for problem and improvement managers)

*Question: why are SLAs being missed?*

- Column chart: Resolution SLA % and Avg CSAT by reassignment count. In the sample data, each extra hand-off drags both down.
- Decomposition tree: SLA breaches by service → group → channel
- Scatter: assignment groups by volume (x) and Resolution SLA % (y), sized by backlog

## Design rules

- One question per page, stated in the page title
- No more than five KPI cards on a page
- Consistent colours: green / amber / red only for status, one neutral palette for everything else
- Every number has a comparison next to it: a target, a prior period, or a peer group
- Row-level security by region, so India and Malaysia leads see their own groups by default
