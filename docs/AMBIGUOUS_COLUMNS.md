# Ambiguous Columns Analysis & Resolutions

This document identifies columns within the manufacturing datasets that present structural or semantic ambiguity. For each column, we define the source of confusion, clarify the intended business meaning, suggest standardized renames, and evaluate the business risks associated with misinterpretation.

---

## 1. Column: status

### Original Ambiguity
The column `status` exists in two separate files within the raw dataset:
1. **Machine Uptime Logs** (`machine_uptime.csv`): Here, `status` represents the physical operational state of the machine on a given date (e.g., `"Running"`, `"Maintenance"`, `"Down"`).
2. **Maintenance Reports** (`maintenance_reports.json`): In this context, `status` refers to the workflow progress or lifecycle stage of the maintenance job ticket (e.g., `"Completed"`, `"In Progress"`, `"Scheduled"`).

When merging or querying these files, name collisions occur. A user querying `status` on a joint record might see conflicting values, such as a machine's state being `"Running"` while the maintenance ticket status is `"Completed"`, or vice versa.

### Resolved Business Meaning
* **Uptime Logs**: The physical operational state of the equipment asset during the logging interval.
* **Maintenance Reports**: The execution stage of the maintenance work order.

### Proposed Rename
* Rename `status` in machine uptime logs to: `machine_operational_state` or `machine_state`
* Rename `status` in maintenance reports to: `work_order_status` or `ticket_status`

### Business Risk if Misunderstood
* **Inaccurate KPI Calculations**: If data pipelines mix these columns, calculations for **Machine Availability** and **Mean Time To Repair (MTTR)** will be distorted. For example, a ticket status of `"In Progress"` might be counted as machine downtime, even if the machine is still operating during the service (e.g., during routine inspections), leading to artificially deflated availability metrics.
* **Operational Confusion**: Control room operators and maintenance dispatchers might see inconsistent statuses on their dashboard (e.g., a dashboard showing a machine is `"Running"` when the repair work is actually still `"In Progress"` and the asset is unsafe to operate), leading to safety violations or equipment damage.

---

## 2. Column: duration_hours

### Original Ambiguity
The column `duration_hours` is logged in the `maintenance_reports.json` file. It represents the active labor hours spent by a technician to perform a maintenance task. However, in manufacturing analytics, "downtime duration" (how long the machine was unavailable for production) is also tracked in hours. 

Without a clear distinction, analysts and plant managers might assume `duration_hours` represents the actual downtime duration of the machine.

### Resolved Business Meaning
The active labor time (in decimal hours) billed or spent by the technician on a specific maintenance ticket. It does *not* necessarily correspond to the machine's downtime.
* *Scenario A*: A technician spends 2 hours doing a preventive maintenance inspection while the machine is running (machine downtime = 0, maintenance duration = 2).
* *Scenario B*: A machine suffers a catastrophic breakdown at 02:00 AM, the technician arrives at 08:00 AM and repairs it in 1 hour (machine downtime = 7 hours, maintenance duration = 1 hour).

### Proposed Rename
* Rename `duration_hours` to: `maintenance_labor_hours` or `repair_work_hours`

### Business Risk if Misunderstood
* **Skewed Cost Analysis**: Misinterpreting labor hours as machine downtime will lead to incorrect calculations of lost production capacity and financial impact. Operations managers will severely underestimate the true cost of unplanned downtime if they rely solely on technician repair duration.
* **Flawed Asset Replacement Decisions**: If MTTR is calculated using total downtime instead of actual repair duration, or vice versa, the maintenance department's efficiency cannot be accurately benchmarked. This could lead to purchasing new machinery unnecessarily under the assumption that a machine is unfixable, when the delay was actually due to spare parts logistics or technician scheduling.
