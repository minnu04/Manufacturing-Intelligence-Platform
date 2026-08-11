# KPI Mapping & Business Value Definition

This document maps raw manufacturing data fields to key performance indicators (KPIs) used to drive operational excellence, monitor asset health, and measure maintenance efficiency.

## 1. Machine Availability
* **Formula**:
  $$\text{Availability (\%)} = \frac{\text{Total Operating Hours}}{\text{Total Calendar Hours}} \times 100$$
  *On a daily basis per machine:*
  $$\text{Availability (\%)} = \frac{\text{uptime\_hours}}{24} \times 100$$
  *(Note: If a machine is undergoing scheduled maintenance, those hours are subtracted from the denominator in standard OEE calculations, but daily raw availability uses calendar hours as the baseline.)*
* **Related Columns**:
  * [uptime_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [date](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [machine_id](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* **Business Importance**:
  Availability is a foundational component of Overall Equipment Effectiveness (OEE). It measures the percentage of scheduled time that an asset is physically capable of producing. Lower availability signals frequent breakdowns, poor maintenance quality, or extended changeovers, all of which directly increase operational costs and reduce factory throughput.
* **Update Frequency**: Daily

## 2. Machine Utilization
* **Formula**:
  $$\text{Utilization (\%)} = \frac{\text{uptime\_hours}}{24 - \text{downtime\_due\_to\_planned\_maintenance}} \times 100$$
  *Or simplified daily utilization:*
  $$\text{Utilization (\%)} = \frac{\text{uptime\_hours}}{24} \times 100$$
* **Related Columns**:
  * [uptime_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [date](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [machine_id](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* **Business Importance**:
  Utilization indicates how much of the available machine capacity is actually being leveraged for production. Low utilization with high availability indicates excess capacity, scheduling bottlenecks (e.g., waiting for raw materials or operator shortage), or a drop in market demand.
* **Update Frequency**: Daily

## 3. Mean Time To Repair (MTTR)
* **Formula**:
  $$\text{MTTR} = \frac{\sum (\text{duration\_hours for Completed Corrective Maintenance})}{\text{Total Count of Completed Corrective Maintenance Events}}$$
* **Related Columns**:
  * [duration_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [maintenance_type](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (where type is `"Corrective"`)
  * [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (where status is `"Completed"`)
* **Business Importance**:
  MTTR measures the responsiveness and efficiency of the maintenance department when an unplanned asset failure occurs. It includes diagnostic, repair, and testing time. A high MTTR indicates slow response times, lack of technician training, inadequate diagnostic tools, or poor availability of spare parts. Reducing MTTR directly increases overall machine uptime.
* **Update Frequency**: Monthly

## 4. Preventive Maintenance Compliance (PMC)
* **Formula**:
  $$\text{PMC (\%)} = \frac{\text{Count of Completed Preventive/Inspection Maintenance Tickets}}{\text{Count of Scheduled Preventive/Inspection Maintenance Tickets}} \times 100$$
* **Related Columns**:
  * [maintenance_type](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (where type is `"Preventive"` or `"Inspection"`)
  * [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv) (where status is `"Completed"`)
  * [date](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* **Business Importance**:
  PMC monitors how diligently the operations team is executing scheduled, proactive maintenance rather than deferring it. Adherence to a preventive schedule is the single most effective way to prevent catastrophic failures, prolong machine lifespan, and maintain high safety and quality standards on the shop floor.
* **Update Frequency**: Weekly

## 5. Maintenance Efficiency
* **Formula**:
  $$\text{Maintenance Efficiency} = \text{Average duration\_hours per Maintenance Type and Technician}$$
  *To track labor utilization and efficiency, average duration is compared to standard estimated task durations:*
  $$\text{Labor Efficiency} = \frac{\text{Standard Duration Hours}}{\text{Actual duration\_hours}} \times 100$$
* **Related Columns**:
  * [duration_hours](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [maintenance_type](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [technician](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
  * [status](file:///c:/Users/SREEJA%20KOMARRAJU/OneDrive/Desktop/stimulted%20work/Manufacturing-Intelligence-Platform/docs/data_dictionary.csv)
* **Business Importance**:
  Assesses labor productivity and process efficiency of the maintenance department. It helps operations management identify high-performing technicians, identify who needs training, optimize shift planning, and refine the standard hours allocated for routine work orders.
* **Update Frequency**: Monthly
