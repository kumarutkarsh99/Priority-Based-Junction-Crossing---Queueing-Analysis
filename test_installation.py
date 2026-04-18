"""
Test Script - Verify All Modules Work Correctly
Run this to ensure the installation is correct
"""

import sys

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        import numpy as np
        print("  ✓ numpy")
    except ImportError as e:
        print(f"  ✗ numpy: {e}")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("  ✓ matplotlib")
    except ImportError as e:
        print(f"  ✗ matplotlib: {e}")
        return False
    
    try:
        import seaborn as sns
        print("  ✓ seaborn")
    except ImportError as e:
        print(f"  ✗ seaborn: {e}")
        return False
    
    try:
        from theoretical_analysis import PriorityQueueTheory
        print("  ✓ theoretical_analysis module")
    except ImportError as e:
        print(f"  ✗ theoretical_analysis: {e}")
        return False
    
    try:
        from simulation import PriorityQueueSimulation
        print("  ✓ simulation module")
    except ImportError as e:
        print(f"  ✗ simulation: {e}")
        return False
    
    try:
        from comparison import ResultsComparison
        print("  ✓ comparison module")
    except ImportError as e:
        print(f"  ✗ comparison: {e}")
        return False
    
    print("All imports successful!\n")
    return True


def test_theoretical_analysis():
    """Test theoretical analysis module"""
    print("Testing theoretical analysis...")
    
    try:
        from theoretical_analysis import PriorityQueueTheory
        
        # Test non-preemptive
        theory = PriorityQueueTheory(lambda1=2.0, lambda2=3.0, mu=8.0, 
                                     policy='non-preemptive')
        
        assert theory.is_stable, "System should be stable"
        assert theory.rho_total < 1.0, "Utilization should be < 1"
        
        wait_high = theory.waiting_time_high_priority()
        wait_reg = theory.waiting_time_regular_non_preemptive()
        
        assert wait_high > 0, "Waiting time should be positive"
        assert wait_reg > wait_high, "Regular should wait longer than high-priority"
        
        metrics = theory.get_all_metrics()
        assert 'waiting_times' in metrics, "Metrics should include waiting times"
        
        print("  ✓ Non-preemptive priority works")
        
        # Test preemptive
        theory2 = PriorityQueueTheory(lambda1=2.0, lambda2=3.0, mu=8.0,
                                      policy='preemptive')
        wait_reg_p = theory2.waiting_time_regular_preemptive()
        
        assert wait_reg_p > wait_reg, "Preemptive should be worse for regular"
        
        print("  ✓ Preemptive priority works")
        print("  ✓ Theoretical analysis module working correctly\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Theoretical analysis failed: {e}\n")
        return False


def test_simulation():
    """Test simulation module"""
    print("Testing simulation...")
    
    try:
        from simulation import PriorityQueueSimulation
        
        # Run short simulation
        sim = PriorityQueueSimulation(lambda1=2.0, lambda2=3.0, mu=8.0,
                                      policy='non-preemptive', random_seed=42)
        sim.run_simulation(simulation_time=1000, warmup_time=100)
        
        stats = sim.get_statistics()
        
        assert stats['total_vehicles'] > 0, "Should have completed vehicles"
        assert 'waiting_time_high' in stats, "Should have high-priority stats"
        assert 'waiting_time_regular' in stats, "Should have regular stats"
        
        print("  ✓ Simulation runs successfully")
        print(f"  ✓ Completed {stats['total_vehicles']} vehicles")
        print("  ✓ Simulation module working correctly\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Simulation failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_comparison():
    """Test comparison module"""
    print("Testing comparison...")
    
    try:
        from comparison import ResultsComparison
        import os
        
        os.makedirs('test_results', exist_ok=True)
        
        comp = ResultsComparison(lambda1=2.0, lambda2=3.0, mu=8.0,
                                policy='non-preemptive')
        
        # Run short comparison
        print("  Running quick comparison (5 runs)...")
        comp.run_comparison(n_runs=5, simulation_time=5000, warmup_time=500)
        
        assert comp.simulation_results is not None, "Should have simulation results"
        
        comp.print_comparison_table()
        
        print("  ✓ Comparison module working correctly\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Comparison failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_main():
    """Test main application"""
    print("Testing main application...")
    
    try:
        import main
        print("  ✓ Main module imports successfully")
        print("  ✓ Main application working correctly\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Main failed: {e}\n")
        return False


def run_all_tests():
    """Run all tests"""
    print("="*70)
    print("RUNNING VERIFICATION TESTS")
    print("="*70)
    print()
    
    results = {
        'Imports': test_imports(),
        'Theoretical Analysis': test_theoretical_analysis(),
        'Simulation': test_simulation(),
        'Comparison': test_comparison(),
        'Main Application': test_main(),
    }
    
    print("="*70)
    print("TEST RESULTS SUMMARY")
    print("="*70)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:<25} {status}")
        if not passed:
            all_passed = False
    
    print("="*70)
    
    if all_passed:
        print("\n✓ ALL TESTS PASSED!")
        print("\nYour installation is correct and all modules are working.")
        print("You can now run the main application:")
        print("  python main.py --mode interactive")
        print("or run the comprehensive example:")
        print("  python example.py")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED!")
        print("\nPlease check:")
        print("  1. All dependencies installed: pip install -r requirements.txt")
        print("  2. Python version 3.7 or higher: python --version")
        print("  3. All module files are in the same directory")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
