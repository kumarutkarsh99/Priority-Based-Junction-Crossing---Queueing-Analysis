"""
Main Application - Priority-Based Junction Crossing Analysis
Complete queueing analysis tool with theoretical and simulation comparison
"""

import sys
import argparse
import numpy as np
from typing import Dict

from theoretical_analysis import PriorityQueueTheory
from simulation import PriorityQueueSimulation, run_multiple_simulations
from comparison import ResultsComparison, sensitivity_analysis, plot_sensitivity_analysis


def run_basic_analysis(lambda1: float, lambda2: float, mu: float, 
                       policy: str = 'non-preemptive'):
    """
    Run basic theoretical analysis
    
    Args:
        lambda1: Arrival rate of high-priority vehicles
        lambda2: Arrival rate of regular vehicles
        mu: Service rate
        policy: Priority policy ('preemptive' or 'non-preemptive')
    """
    print("\n" + "="*80)
    print("THEORETICAL ANALYSIS")
    print("="*80)
    
    theory = PriorityQueueTheory(lambda1, lambda2, mu, policy)
    theory.print_summary()
    
    # Delay violation probabilities
    print("\n" + "="*80)
    print("DELAY VIOLATION ANALYSIS")
    print("="*80)
    
    thresholds = [0.5, 1.0, 2.0, 5.0]
    print(f"\n{'Threshold':<12} {'High-Priority':<20} {'Regular':<20}")
    print("-"*52)
    
    for threshold in thresholds:
        prob_high = theory.delay_violation_probability(threshold, 1)
        prob_regular = theory.delay_violation_probability(threshold, 2)
        print(f"{threshold:<12.2f} {prob_high:<20.6f} {prob_regular:<20.6f}")


def run_single_simulation(lambda1: float, lambda2: float, mu: float,
                         policy: str = 'non-preemptive',
                         simulation_time: float = 10000,
                         warmup_time: float = 1000):
    """
    Run a single simulation replication
    """
    print("\n" + "="*80)
    print("SIMULATION ANALYSIS (Single Run)")
    print("="*80)
    
    sim = PriorityQueueSimulation(lambda1, lambda2, mu, policy, random_seed=42)
    sim.run_simulation(simulation_time, warmup_time)
    stats = sim.get_statistics()
    
    print(f"\nSimulation Parameters:")
    print(f"  Total time: {simulation_time}")
    print(f"  Warmup time: {warmup_time}")
    print(f"  Effective time: {simulation_time - warmup_time}")
    
    print(f"\nVehicles Completed:")
    print(f"  Total: {stats['total_vehicles']}")
    print(f"  High-priority: {stats['high_priority_count']}")
    print(f"  Regular: {stats['regular_count']}")
    
    print(f"\nWaiting Times:")
    print(f"  High-priority: {stats['waiting_time_high']['mean']:.6f} "
          f"(std: {stats['waiting_time_high']['std']:.6f})")
    print(f"  Regular: {stats['waiting_time_regular']['mean']:.6f} "
          f"(std: {stats['waiting_time_regular']['std']:.6f})")
    
    print(f"\nQueue Lengths:")
    print(f"  High-priority: {stats['avg_queue_length_high']:.6f}")
    print(f"  Regular: {stats['avg_queue_length_regular']:.6f}")
    print(f"  Total: {stats['avg_queue_length_total']:.6f}")
    
    # Delay violations
    print(f"\nDelay Violation Probabilities:")
    thresholds = [0.5, 1.0, 2.0, 5.0]
    print(f"{'Threshold':<12} {'High-Priority':<20} {'Regular':<20}")
    print("-"*52)
    
    for threshold in thresholds:
        prob_high = sim.calculate_delay_violation_probability(threshold, 1)
        prob_regular = sim.calculate_delay_violation_probability(threshold, 2)
        print(f"{threshold:<12.2f} {prob_high:<20.6f} {prob_regular:<20.6f}")


def run_full_comparison(lambda1: float, lambda2: float, mu: float,
                       policy: str = 'non-preemptive',
                       n_runs: int = 30,
                       simulation_time: float = 50000,
                       warmup_time: float = 5000):
    """
    Run complete comparison analysis with multiple simulation runs
    """
    comp = ResultsComparison(lambda1, lambda2, mu, policy)
    comp.run_comparison(n_runs, simulation_time, warmup_time)
    comp.print_comparison_table()
    comp.plot_comparison(save_path=f'results/comparison_{policy}.png')


def run_policy_comparison(lambda1: float, lambda2: float, mu: float):
    """
    Compare preemptive vs non-preemptive policies
    """
    print("\n" + "="*80)
    print("POLICY COMPARISON: PREEMPTIVE vs NON-PREEMPTIVE")
    print("="*80)
    
    print(f"\nSystem Parameters:")
    print(f"  λ₁ = {lambda1}, λ₂ = {lambda2}, μ = {mu}")
    print(f"  Total utilization: {(lambda1 + lambda2) / mu:.4f}")
    
    # Theoretical comparison
    theory_np = PriorityQueueTheory(lambda1, lambda2, mu, 'non-preemptive')
    theory_p = PriorityQueueTheory(lambda1, lambda2, mu, 'preemptive')
    
    print(f"\n{'Metric':<40} {'Non-Preemptive':<20} {'Preemptive':<20} {'Difference':<15}")
    print("-"*95)
    
    # High-priority waiting time
    wait_high_np = theory_np.waiting_time_high_priority()
    wait_high_p = theory_p.waiting_time_high_priority()
    diff_high = wait_high_p - wait_high_np
    print(f"{'Waiting Time (High-Priority)':<40} {wait_high_np:<20.6f} "
          f"{wait_high_p:<20.6f} {diff_high:<15.6f}")
    
    # Regular waiting time
    wait_reg_np = theory_np.waiting_time_regular_non_preemptive()
    wait_reg_p = theory_p.waiting_time_regular_preemptive()
    diff_reg = wait_reg_p - wait_reg_np
    print(f"{'Waiting Time (Regular)':<40} {wait_reg_np:<20.6f} "
          f"{wait_reg_p:<20.6f} {diff_reg:<15.6f}")
    
    # Queue lengths
    queue_high_np = theory_np.queue_length_high_priority()
    queue_high_p = theory_p.queue_length_high_priority()
    diff_queue_high = queue_high_p - queue_high_np
    print(f"{'Queue Length (High-Priority)':<40} {queue_high_np:<20.6f} "
          f"{queue_high_p:<20.6f} {diff_queue_high:<15.6f}")
    
    queue_reg_np = theory_np.queue_length_regular()
    queue_reg_p = theory_p.queue_length_regular()
    diff_queue_reg = queue_reg_p - queue_reg_np
    print(f"{'Queue Length (Regular)':<40} {queue_reg_np:<20.6f} "
          f"{queue_reg_p:<20.6f} {diff_queue_reg:<15.6f}")
    
    print("-"*95)
    
    print("\nKey Insights:")
    print(f"  • Preemption {'reduces' if diff_high < 0 else 'increases'} "
          f"high-priority waiting time by {abs(diff_high):.6f}")
    print(f"  • Preemption {'reduces' if diff_reg < 0 else 'increases'} "
          f"regular waiting time by {abs(diff_reg):.6f}")
    print(f"  • Regular vehicles experience {abs(diff_reg/wait_reg_np*100):.2f}% "
          f"{'less' if diff_reg < 0 else 'more'} delay under preemption")


def run_sensitivity(lambda1: float, lambda2: float, mu: float, policy: str):
    """
    Run sensitivity analysis
    """
    print("\n" + "="*80)
    print("SENSITIVITY ANALYSIS")
    print("="*80)
    
    # Vary lambda1
    print("\nVarying λ₁ (high-priority arrival rate)...")
    lambda1_range = np.linspace(0.5, 4.0, 15)
    results_lambda1 = sensitivity_analysis(lambda1, lambda2, mu, policy, 
                                          'lambda1', lambda1_range)
    plot_sensitivity_analysis(results_lambda1, 'λ₁', policy,
                            save_path=f'results/sensitivity_lambda1_{policy}.png')
    
    # Vary lambda2
    print("Varying λ₂ (regular arrival rate)...")
    lambda2_range = np.linspace(0.5, 5.0, 15)
    results_lambda2 = sensitivity_analysis(lambda1, lambda2, mu, policy,
                                          'lambda2', lambda2_range)
    plot_sensitivity_analysis(results_lambda2, 'λ₂', policy,
                            save_path=f'results/sensitivity_lambda2_{policy}.png')
    
    # Vary mu
    print("Varying μ (service rate)...")
    mu_range = np.linspace(6.0, 15.0, 15)
    results_mu = sensitivity_analysis(lambda1, lambda2, mu, policy,
                                     'mu', mu_range)
    plot_sensitivity_analysis(results_mu, 'μ', policy,
                            save_path=f'results/sensitivity_mu_{policy}.png')
    
    print("Sensitivity analysis complete!")


def run_interactive_mode():
    """
    Interactive mode for custom parameter input
    """
    print("\n" + "="*80)
    print("INTERACTIVE MODE - Priority Queue Analysis")
    print("="*80)
    
    try:
        lambda1 = float(input("\nEnter high-priority arrival rate (λ₁): "))
        lambda2 = float(input("Enter regular arrival rate (λ₂): "))
        mu = float(input("Enter service rate (μ): "))
        
        print("\nPriority Policy Options:")
        print("  1. Non-preemptive")
        print("  2. Preemptive")
        policy_choice = input("Select policy (1 or 2): ")
        policy = 'preemptive' if policy_choice == '2' else 'non-preemptive'
        
        print("\nAnalysis Options:")
        print("  1. Theoretical analysis only")
        print("  2. Single simulation run")
        print("  3. Full comparison (theory vs simulation)")
        print("  4. Policy comparison")
        print("  5. Sensitivity analysis")
        
        choice = input("Select option (1-5): ")
        
        if choice == '1':
            run_basic_analysis(lambda1, lambda2, mu, policy)
        elif choice == '2':
            run_single_simulation(lambda1, lambda2, mu, policy)
        elif choice == '3':
            run_full_comparison(lambda1, lambda2, mu, policy)
        elif choice == '4':
            run_policy_comparison(lambda1, lambda2, mu)
        elif choice == '5':
            run_sensitivity(lambda1, lambda2, mu, policy)
        else:
            print("Invalid choice!")
            
    except ValueError as e:
        print(f"Error: Invalid input - {e}")
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Priority-Based Junction Crossing Queueing Analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run theoretical analysis
  python main.py --mode theory --lambda1 2.0 --lambda2 3.0 --mu 8.0
  
  # Run single simulation
  python main.py --mode simulation --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy preemptive
  
  # Run full comparison
  python main.py --mode comparison --lambda1 2.0 --lambda2 3.0 --mu 8.0
  
  # Compare policies
  python main.py --mode policy-compare --lambda1 2.0 --lambda2 3.0 --mu 8.0
  
  # Run sensitivity analysis
  python main.py --mode sensitivity --lambda1 2.0 --lambda2 3.0 --mu 8.0 --policy non-preemptive
  
  # Interactive mode
  python main.py --mode interactive
        """
    )
    
    parser.add_argument('--mode', type=str, 
                       choices=['theory', 'simulation', 'comparison', 
                               'policy-compare', 'sensitivity', 'interactive'],
                       default='interactive',
                       help='Analysis mode to run')
    parser.add_argument('--lambda1', type=float, help='High-priority arrival rate')
    parser.add_argument('--lambda2', type=float, help='Regular arrival rate')
    parser.add_argument('--mu', type=float, help='Service rate')
    parser.add_argument('--policy', type=str, 
                       choices=['preemptive', 'non-preemptive'],
                       default='non-preemptive',
                       help='Priority policy')
    parser.add_argument('--n-runs', type=int, default=30,
                       help='Number of simulation runs for comparison')
    parser.add_argument('--sim-time', type=float, default=50000,
                       help='Simulation time')
    parser.add_argument('--warmup', type=float, default=5000,
                       help='Warmup time')
    
    args = parser.parse_args()
    
    # Create results directory
    import os
    os.makedirs('results', exist_ok=True)
    
    if args.mode == 'interactive':
        run_interactive_mode()
    else:
        # Validate parameters
        if args.lambda1 is None or args.lambda2 is None or args.mu is None:
            print("Error: lambda1, lambda2, and mu are required for non-interactive modes")
            sys.exit(1)
        
        # Check stability
        rho_total = (args.lambda1 + args.lambda2) / args.mu
        if rho_total >= 1.0:
            print(f"Warning: System is unstable (ρ = {rho_total:.4f} >= 1.0)")
            print("Results may not be meaningful.")
            response = input("Continue anyway? (y/n): ")
            if response.lower() != 'y':
                sys.exit(0)
        
        # Run selected mode
        if args.mode == 'theory':
            run_basic_analysis(args.lambda1, args.lambda2, args.mu, args.policy)
        
        elif args.mode == 'simulation':
            run_single_simulation(args.lambda1, args.lambda2, args.mu, args.policy,
                                args.sim_time, args.warmup)
        
        elif args.mode == 'comparison':
            run_full_comparison(args.lambda1, args.lambda2, args.mu, args.policy,
                              args.n_runs, args.sim_time, args.warmup)
        
        elif args.mode == 'policy-compare':
            run_policy_comparison(args.lambda1, args.lambda2, args.mu)
        
        elif args.mode == 'sensitivity':
            run_sensitivity(args.lambda1, args.lambda2, args.mu, args.policy)
    
    print("\n" + "="*80)
    print("Analysis complete!")
    print("="*80)


if __name__ == "__main__":
    main()
