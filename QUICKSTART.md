# Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run Example Analysis

```bash
python example.py
```

This will:
- Run theoretical analysis for both policies
- Validate with simulation (30 runs)
- Generate comparison plots
- Perform sensitivity analysis
- Save all results to `results/` folder

**Expected runtime**: 2-3 minutes

### Step 3: View Results

Check the `results/` folder for:
- `comparison_non-preemptive.png` - Full comparison plots
- `comparison_preemptive.png` - Full comparison plots
- `sensitivity_*.png` - Sensitivity analysis plots

---

## Quick Commands

### 1. Interactive Mode (Easiest)

```bash
python main.py --mode interactive
```

Follow the prompts to enter your parameters and choose analysis type.

### 2. Quick Theoretical Analysis

```bash
python main.py --mode theory --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

### 3. Run Simulation

```bash
python main.py --mode simulation --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

### 4. Compare Theory vs Simulation

```bash
python main.py --mode comparison --lambda1 2.0 --lambda2 3.0 --mu 8.0 --n-runs 30
```

### 5. Compare Policies

```bash
python main.py --mode policy-compare --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

### 6. Sensitivity Analysis

```bash
python main.py --mode sensitivity --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

---

## Understanding Parameters

### Arrival Rates (λ₁, λ₂)
- **Units**: vehicles per time unit (e.g., vehicles/minute)
- **λ₁**: High-priority (emergency vehicles)
  - Typical: 0.5 - 3 vehicles/min
- **λ₂**: Regular vehicles
  - Typical: 3 - 10 vehicles/min

### Service Rate (μ)
- **Units**: vehicles per time unit
- **Meaning**: How fast junction can process vehicles
- **Typical**: 8 - 15 vehicles/min
- **Constraint**: Must have λ₁ + λ₂ < μ (stability)

### Example Scenarios

#### Low Traffic
```bash
python main.py --mode theory --lambda1 1.0 --lambda2 2.0 --mu 8.0
# Result: ρ = 0.375 (very light traffic)
```

#### Moderate Traffic
```bash
python main.py --mode theory --lambda1 2.0 --lambda2 3.0 --mu 8.0
# Result: ρ = 0.625 (moderate traffic)
```

#### Heavy Traffic
```bash
python main.py --mode theory --lambda1 2.5 --lambda2 4.5 --mu 8.0
# Result: ρ = 0.875 (heavy traffic)
```

---

## Common Tasks

### Task: Find Optimal Service Rate

Want to know what service rate you need for target performance?

```python
# Create a custom script
from theoretical_analysis import PriorityQueueTheory

lambda1, lambda2 = 2.0, 3.0
target_wait_high = 0.1  # 6 seconds at 1 veh/min

for mu in [6, 7, 8, 9, 10]:
    theory = PriorityQueueTheory(lambda1, lambda2, mu, 'non-preemptive')
    if theory.is_stable:
        wait = theory.waiting_time_high_priority()
        print(f"μ={mu}: Wait={wait:.4f}, Target met: {wait <= target_wait_high}")
```

### Task: Study Impact of Emergency Vehicle Rate

```bash
python main.py --mode sensitivity --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

Look at `sensitivity_lambda1.png` to see how increasing emergency vehicles affects delays.

### Task: Choose Between Preemptive and Non-Preemptive

```bash
python main.py --mode policy-compare --lambda1 2.0 --lambda2 3.0 --mu 8.0
```

Compare the results:
- If high-priority wait is already low → use non-preemptive
- If high-priority wait is critical → consider preemptive (but note impact on regular)

---

## Troubleshooting

### Error: "System is unstable"

**Problem**: ρ ≥ 1 (arrival rate ≥ service rate)

**Solution**: 
- Reduce λ₁ or λ₂
- Increase μ
- Check: (λ₁ + λ₂) / μ < 1

Example fix:
```bash
# Bad: ρ = 1.0
python main.py --mode theory --lambda1 3.0 --lambda2 5.0 --mu 8.0

# Good: ρ = 0.75
python main.py --mode theory --lambda1 2.0 --lambda2 4.0 --mu 8.0
```

### Simulation Takes Too Long

**Problem**: Large simulation time

**Solution**: Reduce `--sim-time`

```bash
# Fast (10K events)
python main.py --mode simulation --lambda1 2.0 --lambda2 3.0 --mu 8.0 --sim-time 10000

# Slow (100K events)
python main.py --mode simulation --lambda1 2.0 --lambda2 3.0 --mu 8.0 --sim-time 100000
```

---

## Tips for College Project

### 1. Run Multiple Scenarios

Create a script to compare different cases:

```python
scenarios = [
    (1.5, 2.5, 8.0, "Light traffic"),
    (2.0, 3.0, 8.0, "Moderate traffic"),
    (2.5, 4.0, 8.0, "Heavy traffic"),
]

for lambda1, lambda2, mu, desc in scenarios:
    print(f"\n=== {desc} ===")
    # Run analysis...
```

### 2. Generate Comprehensive Report

```bash
python example.py > report.txt
```

This creates a complete analysis report.

### 3. Create Comparison Table

Export results to compare multiple configurations:

```python
import pandas as pd
from theoretical_analysis import PriorityQueueTheory

configs = [
    {'lambda1': 1.5, 'lambda2': 3.0, 'mu': 8.0},
    {'lambda1': 2.0, 'lambda2': 3.0, 'mu': 8.0},
    {'lambda1': 2.5, 'lambda2': 3.0, 'mu': 8.0},
]

results = []
for config in configs:
    theory = PriorityQueueTheory(**config, policy='non-preemptive')
    metrics = theory.get_all_metrics()
    results.append({
        'λ₁': config['lambda1'],
        'λ₂': config['lambda2'],
        'μ': config['mu'],
        'ρ': theory.rho_total,
        'W_high': metrics['waiting_times']['high_priority'],
        'W_regular': metrics['waiting_times']['regular'],
    })

df = pd.DataFrame(results)
print(df.to_string())
```

### 4. Presentation Tips

**For your presentation**:
1. Start with example.py output
2. Show comparison plots (theory vs simulation)
3. Explain policy differences with real numbers
4. Show sensitivity analysis - "what happens if..."
5. Give design recommendations

**Key plots to include**:
- Waiting time comparison (bar chart)
- Queue length comparison (bar chart)
- Sensitivity curves (line plots)
- Utilization breakdown (pie chart)

---

## Next Steps

1. ✅ Run `example.py` to see full capabilities
2. ✅ Try different parameters in interactive mode
3. ✅ Generate plots for your report
4. ✅ Read README.md for detailed theory
5. ✅ Customize analysis for your specific scenario

---

## Getting Help

If something doesn't work:
1. Check parameters: Is ρ < 1?
2. Check installation: `pip list | grep numpy`
3. Check Python version: `python --version` (need 3.7+)
4. Read error messages carefully
5. Review README.md for theory

Good luck with your project! 🚀
