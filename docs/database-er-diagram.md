# Database Entity-Relationship Diagram

```mermaid
erDiagram
    User ||--o{ UserRoleAssignment : has
    Role ||--o{ UserRoleAssignment : assigned
    Role }o--o{ Permission : grants
    Factory ||--o{ Department : contains
    Factory ||--o{ ProductionLine : operates
    Factory ||--o{ Machine : houses
    ProductionLine ||--o{ Machine : includes
    ProductionLine ||--o{ ProductionOrder : executes
    ProductionOrder ||--o{ ProductionRecord : logs
    Machine ||--o{ MachineSensor : monitored_by
    MachineSensor ||--o{ SensorReading : emits
    Machine ||--o{ PredictiveMaintenanceResult : scored_by
    MLModelVersion ||--o{ PredictiveMaintenanceResult : produces
    Machine ||--o{ DowntimeRecord : experiences
    Machine ||--o{ DowntimePrediction : forecasted_by
    Machine ||--o{ MaintenanceWorkOrder : serviced_via
    Factory ||--o{ ProductionCost : incurs
    Product ||--o{ ProductInspection : verified_by
    ProductInspection ||--o{ DefectRecord : records
```
