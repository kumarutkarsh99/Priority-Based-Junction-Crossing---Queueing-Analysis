"""
Comparison and Visualization Module
Compares theoretical analysis with simulation results
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from typing import Dict, List, Tuple
import seaborn as sns

from theoretical_analysis import PriorityQueueTheory
from simulation import PriorityQueueSimulation, run_multiple_simulations

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class ResultsComparison:
    """
    Compare theoretical and simulation results
    """
    
    def __init__(self, lambda1: float, lambda2: float, mu: float, policy: str):
        """
        Initialize comparison
        
        Args:
            lambda1: Arrival rate of high-priority vehicles
            lambda2: Arrival rate of regular vehicles
            mu: Service rate
            policy: Priority policy
        """
        self.lambda1 = lambda1
        self.lambda2 = lambda2
        self.mu = mu
        self.policy = policy
        
        # Get theoretical results
        self.theory = PriorityQueueTheory(lambda1, lambda2, mu, policy)
        self.theoretical_metrics = self.theory.get_all_metrics()
        
        # Simulation results (to be filled)
        self.simulation_results = None
    
    def run_comparison(self, n_runs: int = 30, simulation_time: float = 50000,
                      warmup_time: float = 5000):
        """
        Run simulation and compare with theory
        
        Args:
            n_runs: Number of simulation replications
            simulation_time: Simulation duration
            warmup_time: Warmup period
        """
        print(f"Running {n_runs} simulation replications...")
        self.simulation_results = run_multiple_simulations(
            self.lambda1, self.lambda2, self.mu, self.policy,
            n_runs, simulation_time, warmup_time
        )
        print("Simulation complete!")
    
    def print_comparison_table(self):
        """Print comparison table of theoretical vs simulation results"""
        if self.simulation_results is None:
            print("Run comparison first!")
            return
        
        print("\n" + "="*90)
        print(f"COMPARISON: THEORETICAL vs SIMULATION ({self.policy.upper()} PRIORITY)")
        print("="*90)
        
        print(f"\nSystem Parameters:")
        print(f"  λ₁ (high-priority arrival rate) = {self.lambda1:.4f}")
        print(f"  λ₂ (regular arrival rate) = {self.lambda2:.4f}")
        print(f"  μ (service rate) = {self.mu:.4f}")
        print(f"  ρ (total utilization) = {self.theory.rho_total:.4f}")
        
        # Waiting times comparison
        print(f"\n{'-'*90}")
        print(f"{'Metric':<40} {'Theoretical':<20} {'Simulation':<20} {'Error %':<10}")
        print(f"{'-'*90}")
        
        # High-priority waiting time
        theo_wait_high = self.theoretical_metrics['waiting_times']['high_priority']
        sim_wait_high = self.simulation_results['waiting_time_high']['mean']
        ci_high = self.simulation_results['waiting_time_high']['ci_95']
        error_high = abs(theo_wait_high - sim_wait_high) / theo_wait_high * 100 if theo_wait_high > 0 else 0
        
        print(f"{'Waiting Time (High-Priority)':<40} {theo_wait_high:<20.6f} "
              f"{sim_wait_high:.6f} ± {ci_high:.6f} {error_high:<10.2f}")
        
        # Regular waiting time
        theo_wait_regular = self.theoretical_metrics['waiting_times']['regular']
        sim_wait_regular = self.simulation_results['waiting_time_regular']['mean']
        ci_regular = self.simulation_results['waiting_time_regular']['ci_95']
        error_regular = abs(theo_wait_regular - sim_wait_regular) / theo_wait_regular * 100 if theo_wait_regular > 0 else 0
        
        print(f"{'Waiting Time (Regular)':<40} {theo_wait_regular:<20.6f} "
              f"{sim_wait_regular:.6f} ± {ci_regular:.6f} {error_regular:<10.2f}")
        
        # Queue lengths
        theo_queue_high = self.theoretical_metrics['queue_lengths']['high_priority']
        sim_queue_high = self.simulation_results['queue_length_high']['mean']
        ci_queue_high = self.simulation_results['queue_length_high']['ci_95']
        error_queue_high = abs(theo_queue_high - sim_queue_high) / theo_queue_high * 100 if theo_queue_high > 0 else 0
        
        print(f"{'Queue Length (High-Priority)':<40} {theo_queue_high:<20.6f} "
              f"{sim_queue_high:.6f} ± {ci_queue_high:.6f} {error_queue_high:<10.2f}")
        
        theo_queue_regular = self.theoretical_metrics['queue_lengths']['regular']
        sim_queue_regular = self.simulation_results['queue_length_regular']['mean']
        ci_queue_regular = self.simulation_results['queue_length_regular']['ci_95']
        error_queue_regular = abs(theo_queue_regular - sim_queue_regular) / theo_queue_regular * 100 if theo_queue_regular > 0 else 0
        
        print(f"{'Queue Length (Regular)':<40} {theo_queue_regular:<20.6f} "
              f"{sim_queue_regular:.6f} ± {ci_queue_regular:.6f} {error_queue_regular:<10.2f}")
        
        print(f"{'-'*90}")
        
        # Overall accuracy
        avg_error = np.mean([error_high, error_regular, error_queue_high, error_queue_regular])
        print(f"\nAverage Error: {avg_error:.2f}%")
        print(f"Number of Simulation Runs: {self.simulation_results['n_runs']}")
        print("="*90)
    
    def plot_comparison(self, save_path: str = None):
        """
        Create comprehensive comparison plots
        
        Args:
            save_path: Path to save the figure (optional)
        """
        if self.simulation_results is None:
            print("Run comparison first!")
            return
        
        fig = plt.figure(figsize=(16, 10))
        gs = GridSpec(2, 3, figure=fig, hspace=0.3, wspace=0.3)
        
        # Plot 1: Waiting Time Comparison (Bar chart)
        ax1 = fig.add_subplot(gs[0, 0])
        self._plot_waiting_time_comparison(ax1)
        
        # Plot 2: Queue Length Comparison (Bar chart)
        ax2 = fig.add_subplot(gs[0, 1])
        self._plot_queue_length_comparison(ax2)
        
        # Plot 3: Individual Run Variation (Box plot)
        ax3 = fig.add_subplot(gs[0, 2])
        self._plot_run_variation(ax3)
        
        # Plot 4: Impact on Regular Vehicles
        ax4 = fig.add_subplot(gs[1, 0])
        self._plot_impact_on_regular(ax4)
        
        # Plot 5: Utilization Breakdown
        ax5 = fig.add_subplot(gs[1, 1])
        self._plot_utilization(ax5)
        
        # Plot 6: Error Analysis
        ax6 = fig.add_subplot(gs[1, 2])
        self._plot_error_analysis(ax6)
        
        plt.suptitle(f'Priority Queue Analysis: {self.policy.upper()} Policy\n'
                    f'λ₁={self.lambda1}, λ₂={self.lambda2}, μ={self.mu}, ρ={self.theory.rho_total:.3f}',
                    fontsize=16, fontweight='bold')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Figure saved to {save_path}")
        
        plt.show()
    
    def _plot_waiting_time_comparison(self, ax):
        """Plot waiting time comparison"""
        categories = ['High-Priority', 'Regular']
        
        theo_values = [
            self.theoretical_metrics['waiting_times']['high_priority'],
            self.theoretical_metrics['waiting_times']['regular']
        ]
        
        sim_values = [
            self.simulation_results['waiting_time_high']['mean'],
            self.simulation_results['waiting_time_regular']['mean']
        ]
        
        ci_values = [
            self.simulation_results['waiting_time_high']['ci_95'],
            self.simulation_results['waiting_time_regular']['ci_95']
        ]
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, theo_values, width, label='Theoretical', 
                      alpha=0.8, color='steelblue')
        bars2 = ax.bar(x + width/2, sim_values, width, label='Simulation',
                      alpha=0.8, color='coral', yerr=ci_values, capsize=5)
        
        ax.set_xlabel('Vehicle Class', fontweight='bold')
        ax.set_ylabel('Average Waiting Time', fontweight='bold')
        ax.set_title('Waiting Time Comparison', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.3f}', ha='center', va='bottom', fontsize=8)
    
    def _plot_queue_length_comparison(self, ax):
        """Plot queue length comparison"""
        categories = ['High-Priority', 'Regular', 'Total']
        
        theo_values = [
            self.theoretical_metrics['queue_lengths']['high_priority'],
            self.theoretical_metrics['queue_lengths']['regular'],
            self.theoretical_metrics['queue_lengths']['total']
        ]
        
        sim_values = [
            self.simulation_results['queue_length_high']['mean'],
            self.simulation_results['queue_length_regular']['mean'],
            self.simulation_results['queue_length_high']['mean'] + 
            self.simulation_results['queue_length_regular']['mean']
        ]
        
        ci_values = [
            self.simulation_results['queue_length_high']['ci_95'],
            self.simulation_results['queue_length_regular']['ci_95'],
            np.sqrt(self.simulation_results['queue_length_high']['ci_95']**2 + 
                   self.simulation_results['queue_length_regular']['ci_95']**2)
        ]
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, theo_values, width, label='Theoretical',
                      alpha=0.8, color='steelblue')
        bars2 = ax.bar(x + width/2, sim_values, width, label='Simulation',
                      alpha=0.8, color='coral', yerr=ci_values, capsize=5)
        
        ax.set_xlabel('Queue Type', fontweight='bold')
        ax.set_ylabel('Average Queue Length (vehicles)', fontweight='bold')
        ax.set_title('Queue Length Comparison', fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.2f}', ha='center', va='bottom', fontsize=8)
    
    def _plot_run_variation(self, ax):
        """Plot variation across simulation runs"""
        data_high = [run['waiting_time_high']['mean'] 
                    for run in self.simulation_results['individual_runs']]
        data_regular = [run['waiting_time_regular']['mean'] 
                       for run in self.simulation_results['individual_runs']]
        
        bp = ax.boxplot([data_high, data_regular],
                        labels=['High-Priority', 'Regular'],
                        patch_artist=True,
                        showmeans=True)
        
        # Color the boxes
        colors = ['lightblue', 'lightcoral']
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        # Add theoretical lines
        theo_high = self.theoretical_metrics['waiting_times']['high_priority']
        theo_regular = self.theoretical_metrics['waiting_times']['regular']
        ax.axhline(y=theo_high, color='blue', linestyle='--', linewidth=2, 
                  label='Theoretical (High)', alpha=0.7)
        ax.axhline(y=theo_regular, color='red', linestyle='--', linewidth=2,
                  label='Theoretical (Regular)', alpha=0.7)
        
        ax.set_ylabel('Waiting Time', fontweight='bold')
        ax.set_title(f'Variation Across {self.simulation_results["n_runs"]} Runs', 
                    fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    def _plot_impact_on_regular(self, ax):
        """Plot impact of priority on regular vehicles"""
        impact = self.theoretical_metrics['impact_on_regular']
        
        categories = ['Without\nPriority', 'With\nPriority']
        values = [impact['without_priority'], impact['with_priority']]
        colors = ['green', 'red']
        
        bars = ax.bar(categories, values, color=colors, alpha=0.7, edgecolor='black')
        
        # Add increase annotation
        increase_pct = impact['percentage_increase']
        ax.annotate(f'+{increase_pct:.1f}%',
                   xy=(1, impact['with_priority']),
                   xytext=(1.2, impact['with_priority']),
                   fontsize=12, fontweight='bold', color='red',
                   arrowprops=dict(arrowstyle='->', color='red', lw=2))
        
        ax.set_ylabel('Waiting Time (Regular Vehicles)', fontweight='bold')
        ax.set_title('Impact of Priority on Regular Vehicles', fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=10)
    
    def _plot_utilization(self, ax):
        """Plot utilization breakdown"""
        labels = ['High-Priority\n(ρ₁)', 'Regular\n(ρ₂)', 'Idle\n(1-ρ)']
        sizes = [self.theory.rho1, self.theory.rho2, 1 - self.theory.rho_total]
        colors = ['#ff9999', '#66b3ff', '#99ff99']
        explode = (0.1, 0.1, 0)
        
        ax.pie(sizes, explode=explode, labels=labels, colors=colors,
              autopct='%1.1f%%', shadow=True, startangle=90)
        ax.set_title('Junction Utilization Breakdown', fontweight='bold')
    
    def _plot_error_analysis(self, ax):
        """Plot error analysis"""
        metrics = ['Wait (High)', 'Wait (Reg)', 'Queue (High)', 'Queue (Reg)']
        
        theo_vals = [
            self.theoretical_metrics['waiting_times']['high_priority'],
            self.theoretical_metrics['waiting_times']['regular'],
            self.theoretical_metrics['queue_lengths']['high_priority'],
            self.theoretical_metrics['queue_lengths']['regular']
        ]
        
        sim_vals = [
            self.simulation_results['waiting_time_high']['mean'],
            self.simulation_results['waiting_time_regular']['mean'],
            self.simulation_results['queue_length_high']['mean'],
            self.simulation_results['queue_length_regular']['mean']
        ]
        
        errors = [abs(t - s) / t * 100 if t > 0 else 0 
                 for t, s in zip(theo_vals, sim_vals)]
        
        bars = ax.barh(metrics, errors, color='skyblue', edgecolor='navy')
        ax.set_xlabel('Percentage Error (%)', fontweight='bold')
        ax.set_title('Theory vs Simulation Error', fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        for i, (bar, error) in enumerate(zip(bars, errors)):
            ax.text(error + 0.1, i, f'{error:.2f}%', va='center', fontsize=9)


def sensitivity_analysis(base_lambda1: float, base_lambda2: float, base_mu: float,
                        policy: str, param_to_vary: str, 
                        variation_range: np.ndarray) -> Dict:
    """
    Perform sensitivity analysis by varying one parameter
    
    Args:
        base_lambda1, base_lambda2, base_mu: Base parameter values
        policy: Priority policy
        param_to_vary: 'lambda1', 'lambda2', or 'mu'
        variation_range: Array of values for the parameter
    
    Returns:
        Dictionary with results for each variation
    """
    results = {
        'param_values': variation_range,
        'wait_time_high_theory': [],
        'wait_time_regular_theory': [],
        'wait_time_high_sim': [],
        'wait_time_regular_sim': [],
        'utilization': []
    }
    
    for param_value in variation_range:
        # Set parameters
        if param_to_vary == 'lambda1':
            l1, l2, m = param_value, base_lambda2, base_mu
        elif param_to_vary == 'lambda2':
            l1, l2, m = base_lambda1, param_value, base_mu
        else:  # mu
            l1, l2, m = base_lambda1, base_lambda2, param_value
        
        # Check stability
        if (l1 + l2) / m >= 1.0:
            continue
        
        # Theoretical
        theory = PriorityQueueTheory(l1, l2, m, policy)
        results['wait_time_high_theory'].append(theory.waiting_time_high_priority())
        
        if policy == 'preemptive':
            results['wait_time_regular_theory'].append(
                theory.waiting_time_regular_preemptive())
        else:
            results['wait_time_regular_theory'].append(
                theory.waiting_time_regular_non_preemptive())
        
        results['utilization'].append(theory.rho_total)
        
        # Simulation (single run for speed)
        sim = PriorityQueueSimulation(l1, l2, m, policy, random_seed=42)
        sim.run_simulation(20000, 2000)
        stats = sim.get_statistics()
        
        results['wait_time_high_sim'].append(stats['waiting_time_high']['mean'])
        results['wait_time_regular_sim'].append(stats['waiting_time_regular']['mean'])
    
    return results


def plot_sensitivity_analysis(results: Dict, param_name: str, policy: str,
                              save_path: str = None):
    """Plot sensitivity analysis results"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    param_values = results['param_values'][:len(results['utilization'])]
    
    # Plot 1: High-priority waiting time
    ax1 = axes[0]
    ax1.plot(param_values, results['wait_time_high_theory'], 
            'o-', label='Theory', linewidth=2, markersize=8)
    ax1.plot(param_values, results['wait_time_high_sim'],
            's--', label='Simulation', linewidth=2, markersize=6, alpha=0.7)
    ax1.set_xlabel(param_name, fontweight='bold', fontsize=12)
    ax1.set_ylabel('Waiting Time (High-Priority)', fontweight='bold', fontsize=12)
    ax1.set_title(f'High-Priority Sensitivity ({policy})', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Regular waiting time
    ax2 = axes[1]
    ax2.plot(param_values, results['wait_time_regular_theory'],
            'o-', label='Theory', linewidth=2, markersize=8)
    ax2.plot(param_values, results['wait_time_regular_sim'],
            's--', label='Simulation', linewidth=2, markersize=6, alpha=0.7)
    ax2.set_xlabel(param_name, fontweight='bold', fontsize=12)
    ax2.set_ylabel('Waiting Time (Regular)', fontweight='bold', fontsize=12)
    ax2.set_title(f'Regular Vehicle Sensitivity ({policy})', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


if __name__ == "__main__":
    # Example usage
    print("Running Comparison Analysis...")
    
    # Parameters
    lambda1 = 2.0
    lambda2 = 3.0
    mu = 8.0
    
    for policy in ['non-preemptive', 'preemptive']:
        print(f"\n{'='*70}")
        print(f"POLICY: {policy.upper()}")
        print(f"{'='*70}")
        
        comp = ResultsComparison(lambda1, lambda2, mu, policy)
        comp.run_comparison(n_runs=30, simulation_time=50000, warmup_time=5000)
        comp.print_comparison_table()
        comp.plot_comparison(save_path=f'comparison_{policy}.png')
