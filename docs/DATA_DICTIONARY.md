# Manufacturing Intelligence Platform - Data Dictionary

This document provides a comprehensive schema and operational dictionary for the manufacturing dataset used by the Manufacturing Intelligence Platform (MIP). This data dictionary acts as a single source of truth for analysts, data engineers, and operations teams.

## Dataset Overview
The dataset integrates operational data from three disconnected legacy sources:
1. **Machine Uptime Logs**: Daily metrics capturing asset running times and active states.
2. **Maintenance Reports**: Work order tickets documenting proactive and reactive repairs.
3. **Quality Records**: Defect counts and test results generated during production.

By combining these datasets, the platform enables operations teams to analyze the relationships between machine states, maintenance interventions, and production quality output.

## Metadata
* **Last Updated**: July 14, 2026
* **Maintained By**: MIP Analytics & Engineering Team
* **Target Schema Version**: v1.0.0

---

## Column Specifications

### 1. machine_id
* **Data Type**: `VARCHAR` (Alphanumeric String)
* **Description**: Unique identifier assigned to each production machine or equipment unit.
* **Business Meaning**: Represents the physical asset on the shop floor. Enables grouping and tracking of metrics (uptime, maintenance costs, and quality issues) at the individual machine level.
* **Example Value**: `"M001"`
* **Valid Values / Constraints**: Must match the regex pattern `^M\d{3}$` (e.g., `M001`, `M002`, `M003`). Must exist in the master Asset Registry.
* **Null Handling Policy**: **Strictly NOT NULL**. Missing machine IDs prevent telemetry and maintenance records from being integrated. Rows with null values must be quarantined and reported to the data quality pipeline.
* **Related KPIs**: 
  * [Machine Availability](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#1-machine-availability)
  * [Machine Utilization](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#2-machine-utilization)
  * [Mean Time To Repair (MTTR)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#3-mean-time-to-repair-mttr)
* **Update Frequency**: Real-time / Per event log.

---

### 2. date
* **Data Type**: `DATE` (YYYY-MM-DD)
* **Description**: The calendar date on which the activity was logged.
* **Business Meaning**: Provides the primary temporal key for all timeseries visualizations, daily summaries, and historical trend analyses.
* **Example Value**: `"2025-07-01"`
* **Valid Values / Constraints**: Must be a valid date in the format `YYYY-MM-DD`. Cannot be a future date.
* **Null Handling Policy**: **Strictly NOT NULL**. Records with missing dates are unusable for historical sequencing and must be rejected.
* **Related KPIs**:
  * [Machine Availability](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#1-machine-availability)
  * [Machine Utilization](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#2-machine-utilization)
  * [Preventive Maintenance Compliance (PMC)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#4-preventive-maintenance-compliance-pmc)
* **Update Frequency**: Daily batch load.

---

### 3. uptime_hours
* **Data Type**: `DECIMAL` (Float)
* **Description**: The duration in hours that the machine was running and operating on the specified date.
* **Business Meaning**: Represents the actual productive runtime of the machine. Used to calculate total capacity usage.
* **Example Value**: `23.5`
* **Valid Values / Constraints**: Range must be $0.0 \le \text{uptime\_hours} \le 24.0$.
* **Null Handling Policy**: Default to `0.0` only if the machine operational state is confirmed as "Down" or "Maintenance". If status is unknown, flag as a telemetry failure.
* **Related KPIs**:
  * [Machine Availability](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#1-machine-availability)
  * [Machine Utilization](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#2-machine-utilization)
* **Update Frequency**: Daily batch load.

---

### 4. status
* **Data Type**: `VARCHAR` (Categorical String)
* **Description**: The state of the machine (in uptime logs) or the state of the work order (in maintenance reports).
* **Business Meaning**: Indicates whether an asset is actively producing or if a service request is in a specific phase of its lifecycle.
* **Example Value**: `"Running"` (uptime logs) or `"Completed"` (maintenance reports).
* **Valid Values / Constraints**:
  * *Uptime context*: `["Running", "Maintenance", "Down"]`
  * *Maintenance context*: `["Scheduled", "In Progress", "Completed"]`
* **Null Handling Policy**: For machine uptime logs, defaults to `"Down"` for safety if `uptime_hours` is 0.0. For maintenance reports, defaults to `"Scheduled"`.
* **Related KPIs**:
  * [Machine Availability](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#1-machine-availability)
  * [Mean Time To Repair (MTTR)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#3-mean-time-to-repair-mttr)
  * [Preventive Maintenance Compliance (PMC)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#4-preventive-maintenance-compliance-pmc)
* **Update Frequency**: Real-time or Daily batch.
* **Semantic Note**: See [AMBIGUOUS_COLUMNS.md](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/AMBIGUOUS_COLUMNS.md#1-column-status) for detailed resolution of name collisions.

---

### 5. maintenance_type
* **Data Type**: `VARCHAR` (Categorical String)
* **Description**: The classification of the maintenance task.
* **Business Meaning**: Differentiates proactive scheduling (preventative care) from reactive scheduling (breakdown response).
* **Example Value**: `"Preventive"`
* **Valid Values / Constraints**: Must be one of `["Preventive", "Corrective", "Inspection"]`.
* **Null Handling Policy**: Permissibly `NULL` if no maintenance event occurred on the machine on that date. When merging, defaults to `"None"`.
* **Related KPIs**:
  * [Preventive Maintenance Compliance (PMC)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#4-preventive-maintenance-compliance-pmc)
  * [Maintenance Efficiency](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#5-maintenance-efficiency)
* **Update Frequency**: Per event (upon ticket creation/update).

---

### 6. technician
* **Data Type**: `VARCHAR` (String)
* **Description**: The name or employee ID of the technician executing the maintenance task.
* **Business Meaning**: Used for labor allocation, auditing, and shift productivity tracking.
* **Example Value**: `"John"`
* **Valid Values / Constraints**: Must be a valid technician registered in the Human Resources system.
* **Null Handling Policy**: Permissibly `NULL` if no maintenance occurred on that date. If a maintenance task is logged but technician is missing, default to `"Unassigned"`.
* **Related KPIs**:
  * [Maintenance Efficiency](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#5-maintenance-efficiency)
  * [Mean Time To Repair (MTTR)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#3-mean-time-to-repair-mttr)
* **Update Frequency**: Per event (upon ticket update).

---

### 7. duration_hours
* **Data Type**: `DECIMAL` (Float)
* **Description**: The duration in hours spent by the technician executing the maintenance activity.
* **Business Meaning**: Measures the exact labor resource time consumed by a service task.
* **Example Value**: `2.0`
* **Valid Values / Constraints**: Must be positive: $\text{duration\_hours} \ge 0.0$.
* **Null Handling Policy**: Permissibly `NULL` when no maintenance occurs. If a maintenance ticket is completed but duration is missing, default to standard mean duration for that `maintenance_type` and flag as a ticket exception.
* **Related KPIs**:
  * [Mean Time To Repair (MTTR)](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#3-mean-time-to-repair-mttr)
  * [Maintenance Efficiency](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/KPI_MAPPING.md#5-maintenance-efficiency)
* **Update Frequency**: Per event (upon ticket completion).
* **Semantic Note**: See [AMBIGUOUS_COLUMNS.md](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/AMBIGUOUS_COLUMNS.md#2-column-duration_hours) to avoid confusing this column with machine downtime.
