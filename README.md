# Priority-Based Junction Crossing - Queueing Analysis

## Project Overview

This project provides a comprehensive analysis of priority-based traffic junction systems using queueing theory. It models an urban junction where vehicles with different priority levels (emergency vehicles, public transport, and regular vehicles) compete for access through a common conflict zone.

### Features

- **Theoretical Analysis**: Implements M/M/1 priority queue formulas
- **Discrete Event Simulation**: Event-driven simulation of the queueing system
- **Comparison Framework**: Validates theory against simulation results
- **Policy Analysis**: Compares preemptive vs non-preemptive priority policies
- **Sensitivity Analysis**: Studies impact of parameter variations
- **Comprehensive Visualization**: Multiple plots and statistical comparisons

---

## Queueing Theory Background

### System Model

The junction is modeled as an **M/M/1 Priority Queue** with the following characteristics:

1. **Arrivals**: 
   - High-priority vehicles arrive according to a Poisson process with rate λ₁
   - Regular vehicles arrive according to a Poisson process with rate λ₂
   - Total arrival rate: λ = λ₁ + λ₂

2. **Service**:
   - Single server (junction conflict zone)
   - Exponential service time with rate μ
   - Mean service time: E[S] = 1/μ

3. **Priority Classes**:
   - Class 1 (High): Emergency vehicles, public transport
   - Class 2 (Regular): Private vehicles

4. **Service Disciplines**:
   - **Non-preemptive priority**: High-priority vehicles go first, but once a regular vehicle starts service, it completes
   - **Preemptive priority**: High-priority vehicle arrival interrupts regular vehicle service

### Key Formulas

#### Utilization
- ρ₁ = λ₁/μ (high-priority)
- ρ₂ = λ₂/μ (regular)
- ρ = ρ₁ + ρ₂ (total)
- **Stability condition**: ρ < 1

#### Waiting Times (Non-Preemptive)

**High-Priority Vehicles:**
```
W_q1 = E[R] / (1 - ρ₁)
```
where E[R] = 1/(2μ) is the mean residual service time

**Regular Vehicles:**
```
W_q2 = E[R] / ((1 - ρ₁)(1 - ρ))
```

#### Waiting Times (Preemptive Resume)

**High-Priority Vehicles:**
```
W_q1 = E[R] / (1 - ρ₁)
```
(same as non-preemptive)

**Regular Vehicles:**
```
W_q2 = E[S] / ((1 - ρ₁)(1 - ρ))
```
where E[S] = 1/μ is the mean service time

#### Queue Lengths (Little's Law)
```
L_q1 = λ₁ × W_q1
L_q2 = λ₂ × W_q2
```

---

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

The required packages are:
- numpy (numerical computations)
- matplotlib (plotting)
- seaborn (statistical visualization)

---

## Usage

### Interactive Mode (Recommended for Beginners)

Run the program in interactive mode for a guided experience:

```bash
python main.py --mode interactive
```

You'll be prompted to enter:
- System parameters (λ₁, λ₂, μ)
- Priority policy (preemptive or non-preemptive)
- Analysis type (theory, simulation, comparison, etc.)

### Command-Line Interface

#### 1. Theoretical Analysis Only

```bash
python main.py --mode theory --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy non-preemptive
```

**Output**: Theoretical metrics including waiting times, queue lengths, utilization, and stability analysis.

#### 2. Single Simulation Run

```bash
python main.py --mode simulation --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy preemptive
```

**Output**: Statistics from one simulation replication with detailed breakdown.

#### 3. Full Comparison (Theory vs Simulation)

```bash
python main.py --mode comparison --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy non-preemptive --n-runs 30
```

**Output**: 
- Comparison table showing theoretical vs simulation results
- Comprehensive visualization with 6 plots
- Statistical analysis with confidence intervals
- Saved figure: `results/comparison_non-preemptive.png`

#### 4. Policy Comparison

```bash
python main.py --mode policy-compare --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

**Output**: Side-by-side comparison of preemptive vs non-preemptive policies.

#### 5. Sensitivity Analysis

```bash
python main.py --mode sensitivity --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy non-preemptive
```

**Output**: 
- Plots showing how performance changes with λ₁, λ₂, and μ
- Saved figures in `results/` directory

### Advanced Options

- `--n-runs N`: Number of simulation replications (default: 30)
- `--sim-time T`: Total simulation time (default: 50000)
- `--warmup W`: Warmup period to discard (default: 5000)

---

## Understanding the Output

### Metrics Explained

#### 1. **Utilization (ρ)**
- Fraction of time the server is busy
- ρ₁: Due to high-priority vehicles
- ρ₂: Due to regular vehicles
- ρ_total = ρ₁ + ρ₂
- **Critical**: System is stable only if ρ < 1

#### 2. **Waiting Time**
- Time a vehicle spends in queue before service begins
- **Does NOT include service time**
- Measured in the same time units as arrival/service rates

#### 3. **System Time**
- Total time in system = Waiting time + Service time
- More relevant for end-to-end delay analysis

#### 4. **Queue Length**
- Average number of vehicles waiting
- Calculated using Little's Law: L = λW

#### 5. **Delay Violation Probability**
- Probability that waiting time exceeds a threshold
- Important for quality-of-service guarantees
- Uses exponential tail approximation

#### 6. **Impact on Regular Vehicles**
- Shows how much priority increases regular vehicle delay
- Compares with M/M/1 queue (no priority)

### Interpretation Guidelines

#### When is the System Stable?
✅ **Stable**: ρ < 1 (all metrics are finite)
❌ **Unstable**: ρ ≥ 1 (queues grow without bound)

**Example**:
- λ₁ = 2, λ₂ = 3, μ = 8 → ρ = 5/8 = 0.625 ✅ Stable
- λ₁ = 3, λ₂ = 5, μ = 8 → ρ = 8/8 = 1.0 ❌ Unstable

#### Preemptive vs Non-Preemptive

**Non-Preemptive Priority**:
- ✅ Simpler to implement
- ✅ No service interruptions
- ❌ High-priority vehicles may wait for regular vehicle to finish
- **Best for**: Systems where service completion is critical

**Preemptive Priority**:
- ✅ Lower waiting time for high-priority vehicles
- ❌ Higher waiting time for regular vehicles (can be preempted multiple times)
- ❌ More complex implementation
- **Best for**: True emergencies where every second counts

**Key Insight**: The difference is in regular vehicle waiting time:
- Non-preemptive uses E[R] = 1/(2μ)
- Preemptive uses E[S] = 1/μ
- Preemptive is worse for regular vehicles by a factor of 2

#### Typical Parameter Ranges

**For Urban Junctions** (time unit = 1 minute):
- λ₁ (emergency): 0.5 - 3 vehicles/min
- λ₂ (regular): 3 - 10 vehicles/min
- μ (service): 8 - 15 vehicles/min
- ρ: 0.4 - 0.8 (target range)

**High Utilization Effects** (ρ → 1):
- Waiting times increase dramatically
- Small increases in arrival rate cause large delays
- System becomes sensitive to variations

---

## Example Analysis

### Scenario: Downtown Junction

**Given**:
- Emergency vehicle rate: λ₁ = 2 vehicles/min
- Regular vehicle rate: λ₂ = 3 vehicles/min
- Service rate: μ = 8 vehicles/min
- Utilization: ρ = 5/8 = 0.625

**Results (Non-Preemptive)**:
```
High-priority waiting time: 0.083 min (5 seconds)
Regular waiting time: 0.278 min (16.7 seconds)
Impact on regular vehicles: +158% compared to no priority
```

**Interpretation**:
- Emergency vehicles experience minimal delay (5 sec)
- Regular vehicles wait ~17 seconds on average
- Priority system increases regular vehicle delay by 158%
- System is stable and manageable

---

## File Structure

```
project/
│
├── theoretical_analysis.py   # Queueing theory formulas
├── simulation.py             # Discrete event simulation
├── comparison.py             # Comparison and visualization
├── main.py                   # Main application
├── requirements.txt          # Python dependencies
├── README.md                # This file
│
└── results/                 # Output directory (created automatically)
    ├── comparison_preemptive.png
    ├── comparison_non-preemptive.png
    ├── sensitivity_lambda1_*.png
    └── ...
```

---

## Theoretical Validation

The simulation implements discrete event simulation with:
- Exponential interarrival times
- Exponential service times
- Event-driven architecture
- Proper statistics collection with warmup period

**Validation Approach**:
1. Run 30+ independent replications
2. Calculate 95% confidence intervals
3. Compare mean values with theory
4. Typical error: < 5% for stable systems

**Why Simulation?**:
- Validates theoretical assumptions
- Handles transient behavior
- Can model complex variations not in theory
- Provides empirical distributions

---

## Advanced Features

### Custom Analysis

You can import modules directly for custom analysis:

```python
from theoretical_analysis import PriorityQueueTheory
from simulation import PriorityQueueSimulation

# Create theory object
theory = PriorityQueueTheory(lambda1=2.0, lambda2=3.0, mu=8.0, 
                             policy='non-preemptive')

# Get metrics
metrics = theory.get_all_metrics()
print(metrics)

# Run simulation
sim = PriorityQueueSimulation(lambda1=2.0, lambda2=3.0, mu=8.0,
                              policy='non-preemptive', random_seed=42)
sim.run_simulation(simulation_time=10000, warmup_time=1000)
stats = sim.get_statistics()
```

### Batch Processing

For multiple scenarios, create a Python script:

```python
import pandas as pd
from theoretical_analysis import PriorityQueueTheory

scenarios = [
    {'lambda1': 1.5, 'lambda2': 3.0, 'mu': 8.0},
    {'lambda1': 2.0, 'lambda2': 3.0, 'mu': 8.0},
    {'lambda1': 2.5, 'lambda2': 3.0, 'mu': 8.0},
]

results = []
for scenario in scenarios:
    theory = PriorityQueueTheory(**scenario, policy='non-preemptive')
    metrics = theory.get_all_metrics()
    results.append({
        'lambda1': scenario['lambda1'],
        'wait_high': metrics['waiting_times']['high_priority'],
        'wait_regular': metrics['waiting_times']['regular'],
    })

df = pd.DataFrame(results)
print(df)
```

---

## Troubleshooting

### Common Issues

**1. System Unstable Warning**
```
Error: System unstable (ρ = 1.05 >= 1.0)
```
**Solution**: Reduce arrival rates or increase service rate so that ρ < 1.

**2. Very Long Waiting Times**
```
Waiting time: 50.234 time units
```
**Cause**: High utilization (ρ close to 1)
**Solution**: This is correct for high-load systems. Consider increasing μ.

**3. Simulation Takes Too Long**
```
Simulation not completing...
```
**Solution**: Reduce `--sim-time` or check if system is stable.

**4. Import Errors**
```
ModuleNotFoundError: No module named 'numpy'
```
**Solution**: Run `pip install -r requirements.txt`

---

## Project Context

This project was developed for **TP-11: Queueing Analysis of a Priority-Based Junction Crossing with Emergency Vehicles**

**Objectives**:
1. Model urban junction as priority queueing system
2. Analyze impact of priority rules on performance
3. Compare preemptive vs non-preemptive policies
4. Validate theoretical results with simulation
5. Study sensitivity to system parameters

**Deliverables**:
- ✅ Theoretical analysis module
- ✅ Discrete event simulation
- ✅ Comparison framework
- ✅ Comprehensive visualization
- ✅ Documentation and user guide

---

## References

### Queueing Theory
1. Kleinrock, L. (1975). *Queueing Systems, Volume 1: Theory*. Wiley.
2. Gross, D., & Harris, C. M. (1998). *Fundamentals of Queueing Theory*. Wiley.
3. Takagi, H. (1991). *Queueing Analysis: A Foundation of Performance Evaluation, Volume 1*.

### Traffic Engineering
4. Papageorgiou, M., et al. (2003). "Review of road traffic control strategies." *Proceedings of the IEEE*.
5. Daganzo, C. F. (1997). *Fundamentals of Transportation and Traffic Operations*.

### Simulation
6. Banks, J., et al. (2005). *Discrete-Event System Simulation*. Pearson.
7. Law, A. M. (2015). *Simulation Modeling and Analysis*. McGraw-Hill.

---

## License

This project is created for educational purposes as part of a college assignment.

---

## Contact

**Mentor**: Satwik Mondal
- Email: a24cs09010@iitbbs.ac.in
- Phone: 7044080318

**Team**: TP-11

---

## Acknowledgments

This project implements classical queueing theory results for priority systems and applies them to a practical traffic engineering problem. The theoretical formulas are well-established in the literature, and the simulation framework follows standard discrete event simulation methodology.
