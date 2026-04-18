"""
Example Script - Comprehensive Analysis
Demonstrates all features of the priority queueing analysis tool
"""

import os
import numpy as np
from theoretical_analysis import PriorityQueueTheory
from simulation import run_multiple_simulations
from comparison import ResultsComparison, sensitivity_analysis, plot_sensitivity_analysis

# Create results directory
os.makedirs('results', exist_ok=True)

print("="*80)
print("COMPREHENSIVE PRIORITY QUEUE ANALYSIS - EXAMPLE")
print("="*80)

# Example parameters
lambda1 = 2.0  # Emergency vehicles: 2 per minute
lambda2 = 3.0  # Regular vehicles: 3 per minute
mu = 8.0       # Service rate: 8 per minute

print(f"\nSystem Parameters:")
print(f"  High-priority arrival rate (λ₁): {lambda1} vehicles/min")
print(f"  Regular arrival rate (λ₂): {lambda2} vehicles/min")
print(f"  Service rate (μ): {mu} vehicles/min")
print(f"  Total utilization (ρ): {(lambda1 + lambda2) / mu:.4f}")

# ============================================================================
# PART 1: THEORETICAL ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("PART 1: THEORETICAL ANALYSIS")
print("="*80)

for policy in ['non-preemptive', 'preemptive']:
    print(f"\n{'-'*80}")
    print(f"Policy: {policy.upper()}")
    print(f"{'-'*80}")
    
    theory = PriorityQueueTheory(lambda1, lambda2, mu, policy)
    theory.print_summary()

# ============================================================================
# PART 2: SIMULATION VALIDATION
# ============================================================================
print("\n\n" + "="*80)
print("PART 2: SIMULATION VALIDATION")
print("="*80)

for policy in ['non-preemptive', 'preemptive']:
    print(f"\nRunning comparison for {policy} policy...")
    
    comp = ResultsComparison(lambda1, lambda2, mu, policy)
    comp.run_comparison(n_runs=30, simulation_time=50000, warmup_time=5000)
    comp.print_comparison_table()
    comp.plot_comparison(save_path=f'results/comparison_{policy}.png')

# ============================================================================
# PART 3: POLICY COMPARISON
# ============================================================================
print("\n\n" + "="*80)
print("PART 3: POLICY COMPARISON")
print("="*80)

theory_np = PriorityQueueTheory(lambda1, lambda2, mu, 'non-preemptive')
theory_p = PriorityQueueTheory(lambda1, lambda2, mu, 'preemptive')

print(f"\n{'Metric':<45} {'Non-Preemptive':<18} {'Preemptive':<18} {'Difference':<15}")
print("-"*96)

metrics_to_compare = [
    ('Waiting Time (High-Priority)', 
     theory_np.waiting_time_high_priority(), 
     theory_p.waiting_time_high_priority()),
    
    ('Waiting Time (Regular)', 
     theory_np.waiting_time_regular_non_preemptive(),
     theory_p.waiting_time_regular_preemptive()),
    
    ('Queue Length (High-Priority)',
     theory_np.queue_length_high_priority(),
     theory_p.queue_length_high_priority()),
    
    ('Queue Length (Regular)',
     theory_np.queue_length_regular(),
     theory_p.queue_length_regular()),
    
    ('Total Queue Length',
     theory_np.total_queue_length(),
     theory_p.total_queue_length()),
]

for metric_name, np_value, p_value in metrics_to_compare:
    diff = p_value - np_value
    diff_pct = (diff / np_value * 100) if np_value > 0 else 0
    print(f"{metric_name:<45} {np_value:<18.6f} {p_value:<18.6f} "
          f"{diff:>+8.6f} ({diff_pct:>+6.2f}%)")

print("-"*96)

# Key insights
print("\nKey Insights:")
wait_np = theory_np.waiting_time_regular_non_preemptive()
wait_p = theory_p.waiting_time_regular_preemptive()
increase = (wait_p - wait_np) / wait_np * 100

print(f"• Regular vehicles wait {increase:.2f}% longer under preemptive policy")
print(f"• High-priority waiting times are identical (same formula)")
print(f"• Preemption increases regular queue length by "
      f"{(theory_p.queue_length_regular() - theory_np.queue_length_regular()):.4f} vehicles")

# ============================================================================
# PART 4: DELAY VIOLATION ANALYSIS
# ============================================================================
print("\n\n" + "="*80)
print("PART 4: DELAY VIOLATION ANALYSIS")
print("="*80)

thresholds = [0.1, 0.5, 1.0, 2.0, 5.0]

for policy in ['non-preemptive', 'preemptive']:
    print(f"\n{policy.upper()} Policy:")
    print(f"{'Threshold':<12} {'High-Priority':<18} {'Regular':<18}")
    print("-"*48)
    
    theory = PriorityQueueTheory(lambda1, lambda2, mu, policy)
    
    for threshold in thresholds:
        prob_high = theory.delay_violation_probability(threshold, 1)
        prob_regular = theory.delay_violation_probability(threshold, 2)
        print(f"{threshold:<12.2f} {prob_high:<18.6f} {prob_regular:<18.6f}")

# ============================================================================
# PART 5: SENSITIVITY ANALYSIS
# ============================================================================
print("\n\n" + "="*80)
print("PART 5: SENSITIVITY ANALYSIS")
print("="*80)

policy = 'non-preemptive'

# Sensitivity to lambda1
print(f"\nAnalyzing sensitivity to λ₁ (high-priority arrival rate)...")
lambda1_range = np.linspace(0.5, 4.0, 10)
results_lambda1 = sensitivity_analysis(lambda1, lambda2, mu, policy, 
                                      'lambda1', lambda1_range)
plot_sensitivity_analysis(results_lambda1, 'λ₁', policy,
                         save_path='results/sensitivity_lambda1.png')

# Sensitivity to lambda2
print(f"Analyzing sensitivity to λ₂ (regular arrival rate)...")
lambda2_range = np.linspace(0.5, 5.0, 10)
results_lambda2 = sensitivity_analysis(lambda1, lambda2, mu, policy,
                                      'lambda2', lambda2_range)
plot_sensitivity_analysis(results_lambda2, 'λ₂', policy,
                         save_path='results/sensitivity_lambda2.png')

# Sensitivity to mu
print(f"Analyzing sensitivity to μ (service rate)...")
mu_range = np.linspace(6.0, 12.0, 10)
results_mu = sensitivity_analysis(lambda1, lambda2, mu, policy,
                                 'mu', mu_range)
plot_sensitivity_analysis(results_mu, 'μ', policy,
                         save_path='results/sensitivity_mu.png')

print("\nSensitivity analysis plots saved to results/ directory")

# ============================================================================
# PART 6: DESIGN RECOMMENDATIONS
# ============================================================================
print("\n\n" + "="*80)
print("PART 6: DESIGN RECOMMENDATIONS")
print("="*80)

print(f"\nBased on the analysis with λ₁={lambda1}, λ₂={lambda2}, μ={mu}:")
print()

# Calculate metrics
rho = (lambda1 + lambda2) / mu
wait_high_np = theory_np.waiting_time_high_priority()
wait_reg_np = theory_np.waiting_time_regular_non_preemptive()
wait_reg_p = theory_p.waiting_time_regular_preemptive()

# Recommendations
print("1. SYSTEM STABILITY:")
if rho < 0.7:
    print(f"   ✓ System is healthy (ρ = {rho:.3f})")
    print(f"   ✓ Can handle {((1.0 - rho) * mu):.2f} more vehicles/min before saturation")
elif rho < 0.85:
    print(f"   ⚠ System is moderately loaded (ρ = {rho:.3f})")
    print(f"   ⚠ Only {((1.0 - rho) * mu):.2f} more vehicles/min capacity remaining")
else:
    print(f"   ⚠ System is heavily loaded (ρ = {rho:.3f})")
    print(f"   ⚠ High sensitivity to demand variations")

print("\n2. PRIORITY POLICY SELECTION:")
if wait_high_np < 0.1:  # Less than 6 seconds for 1/min rate
    print("   ✓ NON-PREEMPTIVE recommended:")
    print(f"     - Emergency vehicles already experience low delay ({wait_high_np*60:.1f} seconds)")
    print(f"     - Avoids additional burden on regular vehicles")
    print(f"     - Regular vehicles wait {(wait_reg_p - wait_reg_np)*60:.1f} seconds less")
else:
    print("   ✓ PREEMPTIVE recommended:")
    print(f"     - Emergency vehicle delay is significant ({wait_high_np*60:.1f} seconds)")
    print(f"     - Preemption doesn't help high-priority (same formula)")
    print(f"     - But note: Regular vehicles suffer {increase:.1f}% more delay")

print("\n3. PERFORMANCE TARGETS:")
target_wait = 0.5  # 30 seconds
if wait_high_np <= target_wait:
    print(f"   ✓ Emergency vehicles meet target (≤{target_wait*60:.0f} sec): {wait_high_np*60:.1f} sec")
else:
    print(f"   ✗ Emergency vehicles exceed target (≤{target_wait*60:.0f} sec): {wait_high_np*60:.1f} sec")
    needed_mu = lambda1 / (1 - (lambda1 * target_wait))
    print(f"   → Need to increase service rate to μ ≥ {needed_mu:.2f} vehicles/min")

print("\n4. CAPACITY PLANNING:")
# Calculate for different utilization targets
for target_rho in [0.6, 0.7, 0.8]:
    required_mu = (lambda1 + lambda2) / target_rho
    print(f"   For ρ = {target_rho:.1f}: Need μ ≥ {required_mu:.2f} vehicles/min")

print("\n5. DELAY GUARANTEES:")
print(f"   For 95% of emergency vehicles to wait < 1 minute:")
threshold = 1.0
prob_exceed = theory_np.delay_violation_probability(threshold, 1)
if prob_exceed < 0.05:
    print(f"   ✓ Target achieved (violation prob: {prob_exceed:.4f})")
else:
    print(f"   ✗ Target not met (violation prob: {prob_exceed:.4f})")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n\n" + "="*80)
print("ANALYSIS COMPLETE - SUMMARY")
print("="*80)

print(f"""
Generated Files:
  • results/comparison_non-preemptive.png
  • results/comparison_preemptive.png  
  • results/sensitivity_lambda1.png
  • results/sensitivity_lambda2.png
  • results/sensitivity_mu.png

Key Findings:
  • System utilization: {rho:.3f} ({'STABLE' if rho < 1 else 'UNSTABLE'})
  • Emergency vehicle avg wait (non-preemptive): {wait_high_np*60:.1f} seconds
  • Regular vehicle avg wait (non-preemptive): {wait_reg_np*60:.1f} seconds
  • Regular vehicle avg wait (preemptive): {wait_reg_p*60:.1f} seconds
  • Impact of priority on regular vehicles: +{theory_np.waiting_time_increase_regular()['percentage_increase']:.1f}%

Recommendation:
  {'NON-PREEMPTIVE' if wait_reg_p > wait_reg_np else 'PREEMPTIVE'} priority is recommended for this system.
""")

print("="*80)
print("Review the generated plots and metrics for detailed insights.")
print("="*80)
