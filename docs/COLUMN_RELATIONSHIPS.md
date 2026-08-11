# Business Column Relationships & Cross-Dataset Mappings

This document describes the primary business relationships and correlations that emerge when combining machine operational data, maintenance tracking, and quality reports. Mapping these relationships allows the platform to move from isolated records to integrated operational intelligence.

---

## 1. Relationship: Machine Utilization & Availability (Operational Correlation)

### Definition
This relationship describes the interplay between a machine's capacity to run (Availability) and its actual runtime (Utilization). 
* **Availability** determines the maximum hours a machine is technically ready to work.
* **Utilization** measures what percentage of that ready time was actually used for productive operations.

### Related Columns
* [uptime_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (operational state in uptime logs)
* [duration_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (maintenance duration)

### Business Impact
Understanding this relationship enables plant managers to distinguish between **equipment reliability issues** (low availability due to frequent breakdowns or excessive maintenance) and **process/scheduling bottlenecks** (high availability but low utilization due to material shortages, labor constraints, or poor production planning). 
* Optimizing this relationship prevents unnecessary capital expenditure on new machinery when existing assets are under-utilized.

### Example
* **Scenario**: Machine `M001` has a daily log showing `uptime_hours = 12.0` and `status = "Running"`. The maintenance log shows no maintenance. 
* **Analysis**: The machine was available for the full 24 hours (Availability = 100%), but it only ran for 12 hours (Utilization = 50%). This points to an operational scheduling gap (e.g., no shift scheduled) rather than a maintenance or machine failure issue.

---

## 2. Relationship: Maintenance Performance (Efficiency & Resource Allocation)

### Definition
This relationship correlates the type of maintenance performed (`maintenance_type`), the technician assigned (`technician`), and the active time taken to complete the repair (`duration_hours`). It measures labor productivity and standardizes task durations.

### Related Columns
* [maintenance_type](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [technician](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [duration_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (maintenance labor hours)
* [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (ticket status)

### Business Impact
Evaluating maintenance performance highlights training needs and labor inefficiencies. If certain technicians consistently take significantly longer on "Corrective" maintenance than their peers, it indicates a training gap. 
* Standardizing maintenance durations improves production scheduling accuracy, as plant managers can predict exactly how long a machine will be offline for a specific service type.

### Example
* **Scenario**: The maintenance log records two tickets:
  1. `machine_id: M001`, `maintenance_type: Preventive`, `technician: John`, `duration_hours: 2`
  2. `machine_id: M002`, `maintenance_type: Corrective`, `technician: Alice`, `duration_hours: 5`
* **Analysis**: Proactive maintenance (Preventive) took significantly less time than reactive repair (Corrective). Tracking these values over hundreds of records establishes standard benchmarks (e.g., PM should take 2.0 hours, Corrective should average 4.0 hours) and flags technician performance anomalies.

---

## 3. Relationship: Machine Health Trend (Predictive Failures)

### Definition
This relationship maps the long-term trend of decreasing machine uptime (`uptime_hours`) and the increasing frequency or duration of maintenance activities (`maintenance_type` and `duration_hours`). It represents the mathematical baseline for predictive maintenance modeling.

### Related Columns
* [machine_id](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [date](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [uptime_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* [maintenance_type](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)

### Business Impact
This relationship serves as an early-warning signal for potential catastrophic failure. A gradual decrease in daily uptime (e.g., due to minor micro-stops or overheating) coupled with frequent corrective maintenance requests indicates a rapidly deteriorating asset. 
* By flagging this trend, operations can schedule a major overhaul *before* the machine experiences a complete breakdown, saving tens of thousands of dollars in emergency repair fees and lost production.

### Example
* **Scenario**: Over a 7-day period, Machine `M003` records daily uptime of: `22.4`, `21.0`, `19.5`, `18.0`, `16.2` hours. During this period, the maintenance system logs two `"Corrective"` repairs by technician `David`.
* **Analysis**: The declining uptime hours trend combined with repeated corrective maintenance events signals a critical health deterioration. The platform triggers an automated high-priority alert for the Maintenance Engineer to perform a full system rebuild.
