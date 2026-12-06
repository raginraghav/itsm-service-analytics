"""
Generate a synthetic IT service management (ITSM) dataset.

Creates a small star schema as CSV files:
  dim_date.csv, dim_service.csv, dim_assignment_group.csv, dim_priority.csv,
  fact_ticket.csv

Everything here is randomly generated. No real company or client data is used.

Usage:
    python generate_data.py              # 5,000 tickets, seed 42
    python generate_data.py --tickets 20000 --seed 7
"""
import argparse
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

OUT = Path(__file__).parent

SERVICES = [
    ("SVC01", "Email & Collaboration", "End User"),
    ("SVC02", "Network & VPN", "Infrastructure"),
    ("SVC03", "ERP Application", "Business Apps"),
    ("SVC04", "CRM Application", "Business Apps"),
    ("SVC05", "Laptop & Desktop", "End User"),
    ("SVC06", "Identity & Access", "Security"),
    ("SVC07", "Database Platform", "Infrastructure"),
    ("SVC08", "Cloud Hosting", "Infrastructure"),
]

GROUPS = [
    ("GRP01", "Service Desk L1", "India", 1),
    ("GRP02", "Service Desk L1", "Malaysia", 1),
    ("GRP03", "Infrastructure L2", "India", 2),
    ("GRP04", "Applications L2", "India", 2),
    ("GRP05", "Applications L2", "Malaysia", 2),
    ("GRP06", "Security Operations", "India", 2),
    ("GRP07", "Platform Engineering L3", "India", 3),
]

# priority key, name, response SLA (hours), resolution SLA (hours), weight
PRIORITIES = [
    ("P1", "Critical", 0.25, 4, 0.03),
    ("P2", "High", 1, 8, 0.12),
    ("P3", "Medium", 4, 24, 0.45),
    ("P4", "Low", 8, 72, 0.40),
]

TICKET_TYPES = [("Incident", 0.55), ("Service Request", 0.38), ("Problem", 0.07)]
CHANNELS = [("Portal", 0.48), ("Email", 0.27), ("Phone", 0.15), ("Chat", 0.10)]
STATUSES_OPEN = ["New", "In Progress", "On Hold"]


def weighted(options):
    values, weights = zip(*options)
    return random.choices(values, weights=weights, k=1)[0]


def write_csv(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main(n_tickets: int, seed: int):
    random.seed(seed)
    start = date(2025, 1, 1)
    end = date(2025, 12, 31)
    days = (end - start).days + 1

    # dim_date
    date_rows = []
    for i in range(days):
        d = start + timedelta(days=i)
        date_rows.append([
            int(d.strftime("%Y%m%d")), d.isoformat(), d.year,
            f"Q{(d.month - 1) // 3 + 1}", d.month, d.strftime("%b"),
            d.isocalendar()[1], d.strftime("%a"), int(d.weekday() < 5),
        ])
    write_csv("dim_date.csv",
              ["date_key", "date", "year", "quarter", "month_no", "month",
               "iso_week", "weekday", "is_working_day"], date_rows)

    write_csv("dim_service.csv", ["service_key", "service", "service_line"], SERVICES)
    write_csv("dim_assignment_group.csv",
              ["group_key", "assignment_group", "region", "support_tier"], GROUPS)
    write_csv("dim_priority.csv",
              ["priority_key", "priority", "response_sla_hours", "resolution_sla_hours"],
              [p[:4] for p in PRIORITIES])

    sla = {p[0]: (p[2], p[3]) for p in PRIORITIES}
    prio_weights = [(p[0], p[4]) for p in PRIORITIES]
    as_of = datetime(2026, 1, 5, 9, 0)

    rows = []
    for i in range(1, n_tickets + 1):
        # More tickets on weekdays and in office hours
        while True:
            d = start + timedelta(days=random.randrange(days))
            if d.weekday() < 5 or random.random() < 0.25:
                break
        hour = int(random.triangular(0, 23, 10))
        opened = datetime(d.year, d.month, d.day, hour, random.randrange(60))

        prio = weighted(prio_weights)
        resp_sla, res_sla = sla[prio]
        service = random.choice(SERVICES)
        ttype = weighted(TICKET_TYPES)

        # L1 picks up most tickets; complex ones go straight to L2/L3
        if ttype == "Problem":
            group = random.choice([g for g in GROUPS if g[3] >= 2])
        else:
            group = random.choice([g for g in GROUPS if g[3] == 1]) if random.random() < 0.6 \
                else random.choice(GROUPS)

        response_h = round(random.lognormvariate(0, 0.9) * resp_sla * 0.4, 2)
        resolve_h = round(random.lognormvariate(0, 0.75) * res_sla * 0.42, 2)
        reassignments = random.choices([0, 1, 2, 3, 4], [0.55, 0.25, 0.12, 0.05, 0.03])[0]
        resolve_h = round(resolve_h * (1 + 0.35 * reassignments), 2)

        resolved = opened + timedelta(hours=resolve_h)
        if resolved > as_of or random.random() < 0.015:
            status, resolved_str, resolve_val = random.choice(STATUSES_OPEN), "", ""
            reopened = 0
            csat = ""
        else:
            status = "Closed"
            resolved_str = resolved.isoformat(sep=" ", timespec="minutes")
            resolve_val = resolve_h
            reopened = int(random.random() < 0.04 + 0.03 * reassignments)
            csat = "" if random.random() < 0.6 else \
                max(1, min(5, round(random.gauss(4.4 - 0.4 * reassignments
                                                 - (0.6 if resolve_h > res_sla else 0), 0.7))))

        rows.append([
            f"TKT{i:06d}", int(opened.strftime("%Y%m%d")),
            opened.isoformat(sep=" ", timespec="minutes"), resolved_str,
            service[0], group[0], prio, ttype, weighted(CHANNELS), status,
            response_h, resolve_val,
            int(response_h <= resp_sla),
            "" if resolve_val == "" else int(resolve_h <= res_sla),
            reassignments, reopened,
            int(group[3] == 1 and reassignments == 0 and status == "Closed"),
            csat,
        ])

    write_csv("fact_ticket.csv",
              ["ticket_id", "opened_date_key", "opened_at", "resolved_at",
               "service_key", "group_key", "priority_key", "ticket_type", "channel",
               "status", "response_hours", "resolution_hours", "response_sla_met",
               "resolution_sla_met", "reassignment_count", "reopened",
               "first_contact_resolution", "csat_score"], rows)
    print(f"Wrote {len(rows):,} tickets to {OUT}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tickets", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    main(a.tickets, a.seed)
