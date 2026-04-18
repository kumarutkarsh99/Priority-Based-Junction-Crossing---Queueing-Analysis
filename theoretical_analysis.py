"""
Theoretical Analysis Module for Priority Queueing System
Implements M/M/1 Priority Queue formulas for junction analysis
"""

import numpy as np
from typing import Dict, Tuple
import warnings

class PriorityQueueTheory:
    """
    Theoretical analysis of M/M/1 priority queueing system
    Supports both preemptive and non-preemptive priority policies
    """
    
    def __init__(self, lambda1: float, lambda2: float, mu: float, 
                 policy: str = 'non-preemptive'):
        """
        Initialize priority queue parameters
        
        Args:
            lambda1: Arrival rate of high-priority vehicles (vehicles/time unit)
            lambda2: Arrival rate of regular vehicles (vehicles/time unit)
            mu: Service rate of junction (vehicles/time unit)
            policy: 'preemptive' or 'non-preemptive'
        """
        self.lambda1 = lambda1
        self.lambda2 = lambda2
        self.lambda_total = lambda1 + lambda2
        self.mu = mu
        self.policy = policy.lower()
        
        # Calculate utilization factors
        self.rho1 = lambda1 / mu  # Utilization by high-priority
        self.rho2 = lambda2 / mu  # Utilization by regular
        self.rho_total = self.rho1 + self.rho2  # Total utilization
        
        # Check stability
        self.is_stable = self.rho_total < 1.0
        
    def check_stability(self) -> Tuple[bool, str]:
        """Check if the system is stable"""
        if not self.is_stable:
            return False, f"System unstable: ρ = {self.rho_total:.4f} ≥ 1"
        return True, f"System stable: ρ = {self.rho_total:.4f} < 1"
    
    def mean_service_time(self) -> float:
        """Mean service time E[S]"""
        return 1.0 / self.mu
    
    def mean_residual_service_time(self) -> float:
        """Mean residual service time E[R]"""
        # For exponential service time distribution
        return 1.0 / (2.0 * self.mu)
    
    def waiting_time_high_priority(self) -> float:
        """
        Average waiting time in queue for high-priority vehicles
        W_q1 = E[R] / (1 - ρ1)
        """
        if not self.is_stable:
            warnings.warn("System is unstable!")
            return np.inf
        
        if self.rho1 >= 1.0:
            return np.inf
        
        E_R = self.mean_residual_service_time()
        W_q1 = E_R / (1.0 - self.rho1)
        return W_q1
    
    def waiting_time_regular_non_preemptive(self) -> float:
        """
        Average waiting time in queue for regular vehicles (non-preemptive)
        W_q2 = E[R] / ((1 - ρ1)(1 - ρ1 - ρ2))
        """
        if not self.is_stable:
            warnings.warn("System is unstable!")
            return np.inf
        
        if self.rho1 >= 1.0 or self.rho_total >= 1.0:
            return np.inf
        
        E_R = self.mean_residual_service_time()
        W_q2 = E_R / ((1.0 - self.rho1) * (1.0 - self.rho_total))
        return W_q2
    
    def waiting_time_regular_preemptive(self) -> float:
        """
        Average waiting time in queue for regular vehicles (preemptive resume)
        W_q2 = E[S] / ((1 - ρ1)(1 - ρ1 - ρ2))
        """
        if not self.is_stable:
            warnings.warn("System is unstable!")
            return np.inf
        
        if self.rho1 >= 1.0 or self.rho_total >= 1.0:
            return np.inf
        
        E_S = self.mean_service_time()
        W_q2 = E_S / ((1.0 - self.rho1) * (1.0 - self.rho_total))
        return W_q2
    
    def system_time_high_priority(self) -> float:
        """Total time in system for high-priority vehicles (W1 = W_q1 + E[S])"""
        return self.waiting_time_high_priority() + self.mean_service_time()
    
    def system_time_regular(self) -> float:
        """Total time in system for regular vehicles"""
        if self.policy == 'preemptive':
            W_q2 = self.waiting_time_regular_preemptive()
        else:
            W_q2 = self.waiting_time_regular_non_preemptive()
        return W_q2 + self.mean_service_time()
    
    def queue_length_high_priority(self) -> float:
        """Average queue length for high-priority vehicles (Little's Law)"""
        L_q1 = self.lambda1 * self.waiting_time_high_priority()
        return L_q1
    
    def queue_length_regular(self) -> float:
        """Average queue length for regular vehicles (Little's Law)"""
        if self.policy == 'preemptive':
            W_q2 = self.waiting_time_regular_preemptive()
        else:
            W_q2 = self.waiting_time_regular_non_preemptive()
        L_q2 = self.lambda2 * W_q2
        return L_q2
    
    def total_queue_length(self) -> float:
        """Total average queue length"""
        return self.queue_length_high_priority() + self.queue_length_regular()
    
    def delay_violation_probability(self, threshold: float, priority_class: int = 1) -> float:
        """
        Approximate probability that waiting time exceeds threshold
        Using exponential approximation: P(W > t) ≈ exp(-t/E[W])
        
        Args:
            threshold: Time threshold
            priority_class: 1 for high-priority, 2 for regular
        """
        if priority_class == 1:
            mean_wait = self.waiting_time_high_priority()
        else:
            if self.policy == 'preemptive':
                mean_wait = self.waiting_time_regular_preemptive()
            else:
                mean_wait = self.waiting_time_regular_non_preemptive()
        
        if mean_wait == 0 or np.isinf(mean_wait):
            return 0.0 if mean_wait == 0 else 1.0
        
        # Exponential tail approximation
        prob = np.exp(-threshold / mean_wait)
        return prob
    
    def waiting_time_increase_regular(self) -> Dict[str, float]:
        """
        Calculate increase in waiting time for regular vehicles due to priority
        Compares with M/M/1 queue (no priority)
        """
        # M/M/1 without priority
        if self.rho_total >= 1.0:
            W_no_priority = np.inf
        else:
            W_no_priority = self.rho_total / (self.mu * (1.0 - self.rho_total))
        
        # With priority
        if self.policy == 'preemptive':
            W_with_priority = self.waiting_time_regular_preemptive()
        else:
            W_with_priority = self.waiting_time_regular_non_preemptive()
        
        increase = W_with_priority - W_no_priority
        increase_pct = (increase / W_no_priority * 100) if W_no_priority > 0 else 0
        
        return {
            'without_priority': W_no_priority,
            'with_priority': W_with_priority,
            'absolute_increase': increase,
            'percentage_increase': increase_pct
        }
    
    def get_all_metrics(self) -> Dict:
        """Get all performance metrics"""
        stable, stability_msg = self.check_stability()
        
        metrics = {
            'system_parameters': {
                'lambda1': self.lambda1,
                'lambda2': self.lambda2,
                'lambda_total': self.lambda_total,
                'mu': self.mu,
                'policy': self.policy
            },
            'utilization': {
                'rho1': self.rho1,
                'rho2': self.rho2,
                'rho_total': self.rho_total,
                'is_stable': stable,
                'stability_message': stability_msg
            },
            'waiting_times': {
                'high_priority': self.waiting_time_high_priority(),
                'regular': (self.waiting_time_regular_preemptive() if self.policy == 'preemptive' 
                           else self.waiting_time_regular_non_preemptive())
            },
            'system_times': {
                'high_priority': self.system_time_high_priority(),
                'regular': self.system_time_regular()
            },
            'queue_lengths': {
                'high_priority': self.queue_length_high_priority(),
                'regular': self.queue_length_regular(),
                'total': self.total_queue_length()
            },
            'service_time': {
                'mean': self.mean_service_time(),
                'mean_residual': self.mean_residual_service_time()
            },
            'impact_on_regular': self.waiting_time_increase_regular()
        }
        
        return metrics
    
    def print_summary(self):
        """Print formatted summary of all metrics"""
        metrics = self.get_all_metrics()
        
        print("="*70)
        print(f"PRIORITY QUEUEING SYSTEM ANALYSIS ({self.policy.upper()} PRIORITY)")
        print("="*70)
        
        print("\n--- SYSTEM PARAMETERS ---")
        print(f"High-priority arrival rate (λ₁): {self.lambda1:.4f} vehicles/time")
        print(f"Regular arrival rate (λ₂): {self.lambda2:.4f} vehicles/time")
        print(f"Total arrival rate (λ): {self.lambda_total:.4f} vehicles/time")
        print(f"Service rate (μ): {self.mu:.4f} vehicles/time")
        
        print("\n--- UTILIZATION & STABILITY ---")
        print(f"High-priority utilization (ρ₁): {self.rho1:.4f}")
        print(f"Regular utilization (ρ₂): {self.rho2:.4f}")
        print(f"Total utilization (ρ): {self.rho_total:.4f}")
        print(f"Stability: {metrics['utilization']['stability_message']}")
        
        if self.is_stable:
            print("\n--- WAITING TIMES (in queue) ---")
            print(f"High-priority vehicles: {metrics['waiting_times']['high_priority']:.4f} time units")
            print(f"Regular vehicles: {metrics['waiting_times']['regular']:.4f} time units")
            
            print("\n--- TOTAL SYSTEM TIMES ---")
            print(f"High-priority vehicles: {metrics['system_times']['high_priority']:.4f} time units")
            print(f"Regular vehicles: {metrics['system_times']['regular']:.4f} time units")
            
            print("\n--- QUEUE LENGTHS ---")
            print(f"High-priority queue: {metrics['queue_lengths']['high_priority']:.4f} vehicles")
            print(f"Regular queue: {metrics['queue_lengths']['regular']:.4f} vehicles")
            print(f"Total queue: {metrics['queue_lengths']['total']:.4f} vehicles")
            
            print("\n--- IMPACT ON REGULAR VEHICLES ---")
            impact = metrics['impact_on_regular']
            print(f"Waiting time without priority: {impact['without_priority']:.4f} time units")
            print(f"Waiting time with priority: {impact['with_priority']:.4f} time units")
            print(f"Absolute increase: {impact['absolute_increase']:.4f} time units")
            print(f"Percentage increase: {impact['percentage_increase']:.2f}%")
        
        print("="*70)


if __name__ == "__main__":
    # Example usage
    print("\nExample 1: Non-preemptive Priority")
    queue1 = PriorityQueueTheory(lambda1=2.0, lambda2=3.0, mu=8.0, policy='non-preemptive')
    queue1.print_summary()
    
    print("\n\nExample 2: Preemptive Priority")
    queue2 = PriorityQueueTheory(lambda1=2.0, lambda2=3.0, mu=8.0, policy='preemptive')
    queue2.print_summary()
    
    # Delay violation probability
    print("\n\nDelay Violation Probabilities (threshold = 1.0 time unit):")
    print(f"High-priority (non-preemptive): {queue1.delay_violation_probability(1.0, 1):.4f}")
    print(f"Regular (non-preemptive): {queue1.delay_violation_probability(1.0, 2):.4f}")
    print(f"High-priority (preemptive): {queue2.delay_violation_probability(1.0, 1):.4f}")
    print(f"Regular (preemptive): {queue2.delay_violation_probability(1.0, 2):.4f}")
