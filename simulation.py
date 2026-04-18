"""
Discrete Event Simulation Module for Priority Queueing System
Simulates M/M/1 priority queue with both preemptive and non-preemptive policies
"""

import numpy as np
from typing import List, Dict, Tuple
from dataclasses import dataclass, field
from enum import Enum
import heapq

class EventType(Enum):
    """Types of events in the simulation"""
    ARRIVAL_HIGH = 1
    ARRIVAL_REGULAR = 2
    DEPARTURE = 3

class PriorityClass(Enum):
    """Priority classes"""
    HIGH = 1
    REGULAR = 2

@dataclass(order=True)
class Event:
    """Event in the discrete event simulation"""
    time: float
    event_type: EventType = field(compare=False)
    vehicle_id: int = field(compare=False)
    priority: PriorityClass = field(compare=False)

@dataclass
class Vehicle:
    """Represents a vehicle in the system"""
    id: int
    priority: PriorityClass
    arrival_time: float
    service_start_time: float = -1
    departure_time: float = -1
    waiting_time: float = 0
    service_time: float = 0
    was_preempted: bool = False
    remaining_service: float = 0

class PriorityQueueSimulation:
    """
    Discrete event simulation of M/M/1 priority queueing system
    """
    
    def __init__(self, lambda1: float, lambda2: float, mu: float,
                 policy: str = 'non-preemptive', n_approaches: int = 1,
                 random_seed: int = None):
        """
        Initialize simulation parameters
        
        Args:
            lambda1: Arrival rate of high-priority vehicles
            lambda2: Arrival rate of regular vehicles
            mu: Service rate
            policy: 'preemptive' or 'non-preemptive'
            n_approaches: Number of incoming approaches (for reference)
            random_seed: Random seed for reproducibility
        """
        self.lambda1 = lambda1
        self.lambda2 = lambda2
        self.mu = mu
        self.policy = policy.lower()
        self.n_approaches = n_approaches
        
        # Set random seed
        if random_seed is not None:
            np.random.seed(random_seed)
        
        # Simulation state
        self.current_time = 0.0
        self.event_queue = []  # Priority queue (min-heap)
        self.high_priority_queue = []  # Waiting high-priority vehicles
        self.regular_queue = []  # Waiting regular vehicles
        self.server_busy = False
        self.vehicle_in_service = None
        self.next_vehicle_id = 0
        
        # Statistics
        self.completed_vehicles = []
        self.total_vehicles_arrived = 0
        self.total_high_priority = 0
        self.total_regular = 0
        
        # For time-weighted statistics
        self.area_under_queue_high = 0.0
        self.area_under_queue_regular = 0.0
        self.last_event_time = 0.0
        
    def generate_interarrival_time(self, arrival_rate: float) -> float:
        """Generate exponential interarrival time"""
        return np.random.exponential(1.0 / arrival_rate)
    
    def generate_service_time(self) -> float:
        """Generate exponential service time"""
        return np.random.exponential(1.0 / self.mu)
    
    def schedule_event(self, event: Event):
        """Add event to the event queue"""
        heapq.heappush(self.event_queue, event)
    
    def update_queue_statistics(self):
        """Update time-weighted queue length statistics"""
        time_delta = self.current_time - self.last_event_time
        self.area_under_queue_high += len(self.high_priority_queue) * time_delta
        self.area_under_queue_regular += len(self.regular_queue) * time_delta
        self.last_event_time = self.current_time
    
    def initialize_simulation(self, simulation_time: float):
        """Initialize the first events"""
        self.current_time = 0.0
        self.last_event_time = 0.0
        
        # Schedule first high-priority arrival
        first_arrival_high = self.generate_interarrival_time(self.lambda1)
        if first_arrival_high < simulation_time:
            self.schedule_event(Event(
                time=first_arrival_high,
                event_type=EventType.ARRIVAL_HIGH,
                vehicle_id=self.next_vehicle_id,
                priority=PriorityClass.HIGH
            ))
            self.next_vehicle_id += 1
        
        # Schedule first regular arrival
        first_arrival_regular = self.generate_interarrival_time(self.lambda2)
        if first_arrival_regular < simulation_time:
            self.schedule_event(Event(
                time=first_arrival_regular,
                event_type=EventType.ARRIVAL_REGULAR,
                vehicle_id=self.next_vehicle_id,
                priority=PriorityClass.REGULAR
            ))
            self.next_vehicle_id += 1
    
    def handle_arrival(self, event: Event, simulation_time: float):
        """Handle vehicle arrival event"""
        self.update_queue_statistics()
        self.total_vehicles_arrived += 1
        
        # Create vehicle
        vehicle = Vehicle(
            id=event.vehicle_id,
            priority=event.priority,
            arrival_time=event.time,
            service_time=self.generate_service_time()
        )
        vehicle.remaining_service = vehicle.service_time
        
        # Schedule next arrival of same type
        if event.event_type == EventType.ARRIVAL_HIGH:
            self.total_high_priority += 1
            next_arrival = event.time + self.generate_interarrival_time(self.lambda1)
            if next_arrival < simulation_time:
                self.schedule_event(Event(
                    time=next_arrival,
                    event_type=EventType.ARRIVAL_HIGH,
                    vehicle_id=self.next_vehicle_id,
                    priority=PriorityClass.HIGH
                ))
                self.next_vehicle_id += 1
        else:
            self.total_regular += 1
            next_arrival = event.time + self.generate_interarrival_time(self.lambda2)
            if next_arrival < simulation_time:
                self.schedule_event(Event(
                    time=next_arrival,
                    event_type=EventType.ARRIVAL_REGULAR,
                    vehicle_id=self.next_vehicle_id,
                    priority=PriorityClass.REGULAR
                ))
                self.next_vehicle_id += 1
        
        # Handle preemption if needed
        if (self.policy == 'preemptive' and 
            event.priority == PriorityClass.HIGH and 
            self.server_busy and 
            self.vehicle_in_service.priority == PriorityClass.REGULAR):
            # Preempt current vehicle
            self.preempt_current_vehicle()
            # Start service for high-priority vehicle
            self.start_service(vehicle)
        elif not self.server_busy:
            # Server is idle, start service immediately
            self.start_service(vehicle)
        else:
            # Add to appropriate queue
            if vehicle.priority == PriorityClass.HIGH:
                self.high_priority_queue.append(vehicle)
            else:
                self.regular_queue.append(vehicle)
    
    def preempt_current_vehicle(self):
        """Preempt the current vehicle in service"""
        if self.vehicle_in_service:
            # Calculate remaining service time
            service_so_far = self.current_time - self.vehicle_in_service.service_start_time
            self.vehicle_in_service.remaining_service -= service_so_far
            self.vehicle_in_service.was_preempted = True
            
            # Put back in queue (at front to maintain FCFS within class)
            self.regular_queue.insert(0, self.vehicle_in_service)
            
            # Remove scheduled departure
            # (In practice, we'd filter the event queue, but we'll just ignore it)
            self.server_busy = False
            self.vehicle_in_service = None
    
    def start_service(self, vehicle: Vehicle):
        """Start service for a vehicle"""
        self.server_busy = True
        self.vehicle_in_service = vehicle
        vehicle.service_start_time = self.current_time
        vehicle.waiting_time = self.current_time - vehicle.arrival_time
        
        # Use remaining service time (for preempted vehicles)
        service_duration = vehicle.remaining_service
        
        # Schedule departure
        departure_time = self.current_time + service_duration
        self.schedule_event(Event(
            time=departure_time,
            event_type=EventType.DEPARTURE,
            vehicle_id=vehicle.id,
            priority=vehicle.priority
        ))
    
    def handle_departure(self, event: Event):
        """Handle vehicle departure event"""
        self.update_queue_statistics()
        
        # Complete current vehicle
        if self.vehicle_in_service and self.vehicle_in_service.id == event.vehicle_id:
            self.vehicle_in_service.departure_time = event.time
            self.completed_vehicles.append(self.vehicle_in_service)
            self.server_busy = False
            self.vehicle_in_service = None
            
            # Start service for next vehicle
            next_vehicle = self.get_next_vehicle()
            if next_vehicle:
                self.start_service(next_vehicle)
    
    def get_next_vehicle(self) -> Vehicle:
        """Get next vehicle to serve (priority-based)"""
        # High-priority vehicles first
        if self.high_priority_queue:
            return self.high_priority_queue.pop(0)
        elif self.regular_queue:
            return self.regular_queue.pop(0)
        return None
    
    def run_simulation(self, simulation_time: float, warmup_time: float = 0.0):
        """
        Run the discrete event simulation
        
        Args:
            simulation_time: Total simulation time
            warmup_time: Warmup period to discard for statistics
        """
        self.initialize_simulation(simulation_time)
        
        # Process events
        while self.event_queue:
            event = heapq.heappop(self.event_queue)
            
            if event.time > simulation_time:
                break
            
            self.current_time = event.time
            
            if event.event_type in [EventType.ARRIVAL_HIGH, EventType.ARRIVAL_REGULAR]:
                self.handle_arrival(event, simulation_time)
            elif event.event_type == EventType.DEPARTURE:
                self.handle_departure(event)
        
        # Filter out warmup period
        if warmup_time > 0:
            self.completed_vehicles = [v for v in self.completed_vehicles 
                                      if v.arrival_time >= warmup_time]
    
    def get_statistics(self) -> Dict:
        """Calculate statistics from completed vehicles"""
        if not self.completed_vehicles:
            return {
                'error': 'No completed vehicles to analyze'
            }
        
        # Separate by priority
        high_priority = [v for v in self.completed_vehicles 
                        if v.priority == PriorityClass.HIGH]
        regular = [v for v in self.completed_vehicles 
                  if v.priority == PriorityClass.REGULAR]
        
        # Calculate statistics
        stats = {
            'total_vehicles': len(self.completed_vehicles),
            'high_priority_count': len(high_priority),
            'regular_count': len(regular),
        }
        
        # Waiting times
        if high_priority:
            wait_times_high = [v.waiting_time for v in high_priority]
            stats['waiting_time_high'] = {
                'mean': np.mean(wait_times_high),
                'std': np.std(wait_times_high),
                'min': np.min(wait_times_high),
                'max': np.max(wait_times_high)
            }
        else:
            stats['waiting_time_high'] = {'mean': 0, 'std': 0, 'min': 0, 'max': 0}
        
        if regular:
            wait_times_regular = [v.waiting_time for v in regular]
            stats['waiting_time_regular'] = {
                'mean': np.mean(wait_times_regular),
                'std': np.std(wait_times_regular),
                'min': np.min(wait_times_regular),
                'max': np.max(wait_times_regular)
            }
        else:
            stats['waiting_time_regular'] = {'mean': 0, 'std': 0, 'min': 0, 'max': 0}
        
        # System times
        if high_priority:
            system_times_high = [v.departure_time - v.arrival_time for v in high_priority]
            stats['system_time_high'] = {
                'mean': np.mean(system_times_high),
                'std': np.std(system_times_high)
            }
        else:
            stats['system_time_high'] = {'mean': 0, 'std': 0}
        
        if regular:
            system_times_regular = [v.departure_time - v.arrival_time for v in regular]
            stats['system_time_regular'] = {
                'mean': np.mean(system_times_regular),
                'std': np.std(system_times_regular)
            }
        else:
            stats['system_time_regular'] = {'mean': 0, 'std': 0}
        
        # Queue lengths (time-averaged)
        total_time = self.current_time - self.last_event_time
        if total_time > 0:
            stats['avg_queue_length_high'] = self.area_under_queue_high / total_time
            stats['avg_queue_length_regular'] = self.area_under_queue_regular / total_time
            stats['avg_queue_length_total'] = (self.area_under_queue_high + 
                                               self.area_under_queue_regular) / total_time
        else:
            stats['avg_queue_length_high'] = 0
            stats['avg_queue_length_regular'] = 0
            stats['avg_queue_length_total'] = 0
        
        # Utilization
        stats['utilization'] = {
            'rho1': self.lambda1 / self.mu,
            'rho2': self.lambda2 / self.mu,
            'rho_total': (self.lambda1 + self.lambda2) / self.mu
        }
        
        return stats
    
    def calculate_delay_violation_probability(self, threshold: float, 
                                              priority_class: int = 1) -> float:
        """
        Calculate empirical probability that waiting time exceeds threshold
        
        Args:
            threshold: Time threshold
            priority_class: 1 for high-priority, 2 for regular
        """
        if priority_class == 1:
            vehicles = [v for v in self.completed_vehicles 
                       if v.priority == PriorityClass.HIGH]
        else:
            vehicles = [v for v in self.completed_vehicles 
                       if v.priority == PriorityClass.REGULAR]
        
        if not vehicles:
            return 0.0
        
        violations = sum(1 for v in vehicles if v.waiting_time > threshold)
        return violations / len(vehicles)


def run_multiple_simulations(lambda1: float, lambda2: float, mu: float,
                            policy: str, n_runs: int = 30,
                            simulation_time: float = 10000,
                            warmup_time: float = 1000) -> Dict:
    """
    Run multiple simulation replications and aggregate results
    
    Args:
        lambda1: Arrival rate of high-priority vehicles
        lambda2: Arrival rate of regular vehicles
        mu: Service rate
        policy: Priority policy
        n_runs: Number of simulation runs
        simulation_time: Simulation time for each run
        warmup_time: Warmup period
    """
    all_stats = []
    
    for i in range(n_runs):
        sim = PriorityQueueSimulation(lambda1, lambda2, mu, policy, random_seed=i)
        sim.run_simulation(simulation_time, warmup_time)
        stats = sim.get_statistics()
        all_stats.append(stats)
    
    # Aggregate results
    wait_times_high = [s['waiting_time_high']['mean'] for s in all_stats]
    wait_times_regular = [s['waiting_time_regular']['mean'] for s in all_stats]
    queue_lengths_high = [s['avg_queue_length_high'] for s in all_stats]
    queue_lengths_regular = [s['avg_queue_length_regular'] for s in all_stats]
    
    aggregated = {
        'waiting_time_high': {
            'mean': np.mean(wait_times_high),
            'std': np.std(wait_times_high),
            'ci_95': 1.96 * np.std(wait_times_high) / np.sqrt(n_runs)
        },
        'waiting_time_regular': {
            'mean': np.mean(wait_times_regular),
            'std': np.std(wait_times_regular),
            'ci_95': 1.96 * np.std(wait_times_regular) / np.sqrt(n_runs)
        },
        'queue_length_high': {
            'mean': np.mean(queue_lengths_high),
            'std': np.std(queue_lengths_high),
            'ci_95': 1.96 * np.std(queue_lengths_high) / np.sqrt(n_runs)
        },
        'queue_length_regular': {
            'mean': np.mean(queue_lengths_regular),
            'std': np.std(queue_lengths_regular),
            'ci_95': 1.96 * np.std(queue_lengths_regular) / np.sqrt(n_runs)
        },
        'n_runs': n_runs,
        'individual_runs': all_stats
    }
    
    return aggregated


if __name__ == "__main__":
    # Example simulation
    print("Running Priority Queue Simulation...")
    print("="*70)
    
    lambda1 = 2.0
    lambda2 = 3.0
    mu = 8.0
    
    for policy in ['non-preemptive', 'preemptive']:
        print(f"\nPolicy: {policy.upper()}")
        print("-"*70)
        
        sim = PriorityQueueSimulation(lambda1, lambda2, mu, policy, random_seed=42)
        sim.run_simulation(simulation_time=10000, warmup_time=1000)
        stats = sim.get_statistics()
        
        print(f"Total vehicles completed: {stats['total_vehicles']}")
        print(f"High-priority: {stats['high_priority_count']}")
        print(f"Regular: {stats['regular_count']}")
        print(f"\nWaiting times:")
        print(f"  High-priority: {stats['waiting_time_high']['mean']:.4f} ± {stats['waiting_time_high']['std']:.4f}")
        print(f"  Regular: {stats['waiting_time_regular']['mean']:.4f} ± {stats['waiting_time_regular']['std']:.4f}")
        print(f"\nQueue lengths:")
        print(f"  High-priority: {stats['avg_queue_length_high']:.4f}")
        print(f"  Regular: {stats['avg_queue_length_regular']:.4f}")
        
        # Delay violation
        threshold = 1.0
        prob_high = sim.calculate_delay_violation_probability(threshold, 1)
        prob_regular = sim.calculate_delay_violation_probability(threshold, 2)
        print(f"\nDelay violation probability (threshold={threshold}):")
        print(f"  High-priority: {prob_high:.4f}")
        print(f"  Regular: {prob_regular:.4f}")
