
# ForgeIQ

## Intelligent Manufacturing & Industrial Optimisation System

ForgeIQ is an industrial digital twin prototype developed to simulate, analyse and optimise manufacturing operations within a discrete production environment.

The project combines manufacturing engineering, industrial automation, statistical quality control, equipment reliability and software engineering into a single interactive platform.

## Project Objectives

- Simulate a multi-stage manufacturing production line.
- Identify production bottlenecks and capacity constraints.
- Calculate Overall Equipment Effectiveness (OEE).
- Monitor equipment health and deterioration.
- Analyse manufacturing quality and process capability.
- Evaluate automatic maintenance strategies.
- Optimise production parameters using repeated stochastic simulations.
- Generate automated engineering performance reports.

## Manufacturing Process

The simulated factory consists of five manufacturing stations:

| Station | Cycle Time | Theoretical Capacity |
|---|---:|---:|
| Material Preparation | 1.5 min | 40 units/hr |
| CNC Machining | 2.5 min | 24 units/hr |
| Drilling | 1.8 min | 33.33 units/hr |
| Surface Finishing | 2.0 min | 30 units/hr |
| Quality Inspection | 1.0 min | 60 units/hr |

The CNC machining station represents the theoretical production bottleneck, limiting sustained manufacturing throughput to 24 units per hour under ideal operating conditions.

## System Architecture

```mermaid
flowchart TD
    A[Production Configuration] --> B[Discrete Event Simulation]
    B --> C[Machine Models]
    C --> D[Production Analytics]
    C --> E[Quality Control]
    C --> F[Maintenance Monitoring]
    D --> G[Production Optimisation]
    E --> G
    F --> G
    D --> H[Interactive Dashboard]
    E --> H
    F --> H
    G --> H
    H --> I[Engineering Reports]
```

## Core Features

### 1. Manufacturing Digital Twin

- Discrete event simulation using SimPy.
- Stochastic component arrivals.
- Sequential manufacturing operations.
- Equipment resource allocation.
- Production queue monitoring.
- Work-in-progress tracking.
- Component rejection and interruption modelling.

### 2. Production Analytics

- Overall Equipment Effectiveness.
- Equipment availability.
- Equipment performance.
- Manufacturing quality rate.
- Machine utilisation.
- Production throughput.
- Manufacturing yield.
- Waiting time and lead time analysis.
- Bottleneck identification.

### 3. Statistical Quality Control

- Simulated dimensional inspection.
- Upper and lower specification limits.
- Manufacturing tolerance analysis.
- Process capability estimates.
- Statistical process control charts.
- Equipment wear and dimensional drift modelling.
- Product acceptance and rejection analysis.

### 4. Predictive Maintenance Prototype

- Equipment health monitoring.
- Temperature monitoring.
- Vibration monitoring.
- Condition-based maintenance classification.
- Estimated remaining operating life.
- Automatic maintenance interventions.
- Maintenance history and downtime tracking.

The maintenance module uses simulated condition thresholds and simplified wear models rather than a trained predictive maintenance algorithm.

### 5. Production Optimisation

- Multiple production arrival intervals.
- Repeated stochastic simulation experiments.
- Throughput comparison.
- Work-in-progress constraints.
- Waiting time constraints.
- Production yield analysis.
- Equipment efficiency comparison.
- Recommended feasible operating conditions.

### 6. Automated Engineering Reports

ForgeIQ generates formatted Excel workbooks containing:

- Executive Summary
- Equipment Performance
- Production History
- Quality Inspection
- Process Capability
- Maintenance History
- Equipment History
- Optimisation Results

Individual manufacturing datasets can also be exported as CSV files.

## Engineering Methodology

### Overall Equipment Effectiveness

OEE = Availability x Performance x Quality

Availability = Run Time / Planned Production Time

Performance = Ideal Cycle Time x Total Units / Run Time

Quality = Good Units / Total Units

Mean machine OEE is reported as an equipment-level summary and should not be interpreted as overall production-line OEE.

### Production Throughput

Throughput = Completed Units / Simulation Duration in Hours

### Equipment Utilisation

Utilisation = Recorded Operating Time / Planned Production Time

### Manufacturing Yield

Yield = Completed Units / (Completed Units + Rejected Units)

### Component Conservation

Components Started = Completed Units + Rejected Units + Interrupted Units + Work in Progress

### Process Capability

Cp = (USL - LSL) / (6 x Standard Deviation)

Cpk = Minimum of:

- (USL - Mean) / (3 x Standard Deviation)
- (Mean - LSL) / (3 x Standard Deviation)

The current implementation uses overall sample standard deviation. These estimates are therefore closer to Pp and Ppk than formal within-process Cp and Cpk indices.

### Equipment Deterioration

Equipment condition is represented using simulated health, temperature and vibration parameters.

Progressive deterioration influences:

- Manufacturing defect probability.
- Dimensional variation.
- Process mean drift.
- Maintenance requirements.
- Production availability.

## Verification and Testing

The project includes 15 engineering verification tests covering:

- Machine production.
- Machine stop behaviour.
- Machine repair.
- Perfect OEE calculation.
- Known OEE calculation.
- Zero production.
- Quality record integrity.
- Process capability.
- Equipment wear and quality.
- Maintenance classification.
- Component conservation.
- Production capacity.
- Automatic maintenance.
- Simulation reproducibility.
- Simulation boundary conditions.

Additional tests cover individual modules, optimisation experiments and Excel report generation.

## Sensitivity Analysis

Eight manufacturing scenarios were investigated using five simulation replications per scenario.

A total of 40 simulation runs were performed.

The experimental scenarios include:

- Baseline operating conditions.
- High production demand.
- Low production demand.
- Moderate equipment wear.
- Severe equipment wear.
- Disabled automatic maintenance.
- Worn equipment without maintenance.
- High demand combined with worn equipment.

The experiments evaluate the effects of production demand, equipment condition and maintenance policies on manufacturing performance.

## Technologies Used

| Technology | Application |
|---|---|
| Python | Core application development |
| SimPy | Discrete event simulation |
| NumPy | Statistical modelling |
| Pandas | Engineering data analysis |
| Plotly | Interactive visualisation |
| Streamlit | User interface and dashboard |
| OpenPyXL | Automated Excel reporting |
| Git | Version control |
| VS Code | Development environment |

## Project Structure

```text
ForgeIQ/
├── app.py
├── machine.py
├── factory.py
├── production.py
├── quality.py
├── maintenance.py
├── analytics.py
├── integrated_factory.py
├── optimisation.py
├── reports.py
├── sensitivity_analysis.py
├── test_machine.py
├── test_factory.py
├── test_production.py
├── test_analytics.py
├── test_quality.py
├── test_maintenance.py
├── test_integrated.py
├── test_optimisation.py
├── test_reports.py
├── test_validation.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository and create a Python virtual environment.

```bash
python -m venv .venv
```

Install the required dependencies.

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python -m streamlit run app.py
```

Windows PowerShell users can run the application directly through the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Running Engineering Tests

```bash
python test_validation.py
```

## Running Sensitivity Analysis

```bash
python sensitivity_analysis.py
```

## Model Assumptions and Limitations

- Manufacturing data is synthetically generated.
- Machine cycle times are simplified and fixed.
- Equipment deterioration is represented by illustrative stochastic models.
- Maintenance interventions restore equipment to an idealised healthy condition.
- Maintenance thresholds are not manufacturer-certified.
- Production queues have unlimited capacity.
- Waiting and lead time analysis focuses on completed components.
- Optimisation results are limited to the evaluated operating conditions.
- The model has not been validated against physical manufacturing equipment.
- ForgeIQ is an educational engineering prototype and not a production-certified industrial control system.

## Future Development

- Integration with physical industrial sensors.
- PLC and OPC UA connectivity.
- Real-time equipment telemetry.
- Industrial IoT integration.
- Machine learning-based failure prediction.
- Manufacturing energy consumption modelling.
- Multi-machine production capacity optimisation.
- Industrial database integration.
- Validation against real manufacturing datasets.

## Author

Katie Moore

Independent Engineering Portfolio Project

## Engineering Disciplines

Manufacturing Engineering | Industrial Engineering |
Mechanical Engineering | Reliability Engineering |
Software Engineering | Industrial Automation |
Statistical Quality Control | Operations Research
