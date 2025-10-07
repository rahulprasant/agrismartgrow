import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from scipy.optimize import linprog, minimize
import json
import os

class ResourceOptimizer:
    def __init__(self):
        self.optimization_history = []
        self.load_optimization_data()
    
    def load_optimization_data(self):
        """Load optimization history from storage"""
        try:
            if os.path.exists('optimization_history.json'):
                with open('optimization_history.json', 'r') as f:
                    self.optimization_history = json.load(f)
        except Exception as e:
            print(f"Error loading optimization data: {e}")
            self.optimization_history = []
    
    def save_optimization_data(self):
        """Save optimization history to storage"""
        try:
            with open('optimization_history.json', 'w') as f:
                json.dump(self.optimization_history, f, indent=2)
        except Exception as e:
            print(f"Error saving optimization data: {e}")
    
    def optimize_water_allocation(self, total_water, water_cost, efficiency_target, priority_crop):
        """
        Use dynamic programming to optimize water allocation across fields
        """
        try:
            # Define sample fields for optimization (in production, would come from field manager)
            fields = [
                {'id': 'field_1', 'crop': 'Wheat', 'area': 2.5, 'water_requirement': 400, 'yield_potential': 3.2},
                {'id': 'field_2', 'crop': 'Corn', 'area': 1.8, 'water_requirement': 500, 'yield_potential': 4.1},
                {'id': 'field_3', 'crop': 'Rice', 'area': 3.0, 'water_requirement': 700, 'yield_potential': 2.8},
                {'id': 'field_4', 'crop': priority_crop, 'area': 2.0, 'water_requirement': 350, 'yield_potential': 3.8},
                {'id': 'field_5', 'crop': 'Soybeans', 'area': 1.5, 'water_requirement': 300, 'yield_potential': 2.1}
            ]
            
            # Dynamic programming approach for water allocation
            n_fields = len(fields)
            water_units = int(total_water / 100)  # Discretize water in 100L units
            
            # DP table: dp[i][w] = maximum yield using first i fields with w water units
            dp = np.zeros((n_fields + 1, water_units + 1))
            allocation_track = np.zeros((n_fields + 1, water_units + 1), dtype=int)
            
            # Fill DP table
            for i in range(1, n_fields + 1):
                field = fields[i-1]
                min_water = int(field['water_requirement'] * field['area'] / 100)  # Minimum water needed
                
                for w in range(water_units + 1):
                    # Option 1: Don't allocate water to this field
                    dp[i][w] = dp[i-1][w]
                    allocation_track[i][w] = 0
                    
                    # Option 2: Allocate water to this field
                    for water_allocated in range(min_water, min(w + 1, min_water * 3)):  # Up to 3x minimum
                        efficiency_factor = min(1.0, water_allocated / min_water)
                        crop_priority = 1.2 if field['crop'] == priority_crop else 1.0
                        
                        yield_value = (field['yield_potential'] * field['area'] * 
                                     efficiency_factor * crop_priority)
                        
                        if dp[i-1][w - water_allocated] + yield_value > dp[i][w]:
                            dp[i][w] = dp[i-1][w - water_allocated] + yield_value
                            allocation_track[i][w] = water_allocated
            
            # Backtrack to find optimal allocation
            allocations = []
            remaining_water = water_units
            
            for i in range(n_fields, 0, -1):
                water_allocated = allocation_track[i][remaining_water]
                allocations.append({
                    'field': fields[i-1]['id'],
                    'crop': fields[i-1]['crop'],
                    'amount': water_allocated * 100,  # Convert back to liters
                    'efficiency': min(100, (water_allocated * 100) / (fields[i-1]['water_requirement'] * fields[i-1]['area']) * 100)
                })
                remaining_water -= water_allocated
            
            allocations.reverse()
            
            # Calculate results
            total_water_used = sum(alloc['amount'] for alloc in allocations)
            total_cost = total_water_used * water_cost
            achieved_efficiency = (total_water_used / total_water) * 100 if total_water > 0 else 0
            estimated_savings = max(0, (total_water - total_water_used) * water_cost)
            
            result = {
                'allocations': allocations,
                'total_cost': total_cost,
                'water_used': total_water_used,
                'efficiency': achieved_efficiency,
                'savings': estimated_savings,
                'optimization_date': datetime.now().isoformat()
            }
            
            # Save to history
            self.optimization_history.append({
                'type': 'water_allocation',
                'result': result,
                'timestamp': datetime.now().isoformat()
            })
            self.save_optimization_data()
            
            return result
            
        except Exception as e:
            print(f"Error in water optimization: {e}")
            return None
    
    def optimize_fertilizer_distribution(self, fertilizer_budget, npk_ratio, application_method, timing):
        """
        Optimize fertilizer distribution using linear programming
        """
        try:
            # Parse NPK ratio
            npk_parts = [float(x) for x in npk_ratio.split('-')]
            n_ratio, p_ratio, k_ratio = npk_parts[0], npk_parts[1], npk_parts[2]
            
            # Define fields with nutrient needs
            fields = [
                {'name': 'Field A', 'area': 2.5, 'n_need': 120, 'p_need': 60, 'k_need': 80, 'soil_test': 'medium'},
                {'name': 'Field B', 'area': 1.8, 'n_need': 100, 'p_need': 40, 'k_need': 60, 'soil_test': 'low'},
                {'name': 'Field C', 'area': 3.0, 'n_need': 140, 'p_need': 70, 'k_need': 90, 'soil_test': 'high'},
                {'name': 'Field D', 'area': 2.0, 'n_need': 110, 'p_need': 50, 'k_need': 70, 'soil_test': 'medium'},
                {'name': 'Field E', 'area': 1.5, 'n_need': 90, 'p_need': 35, 'k_need': 50, 'soil_test': 'low'}
            ]
            
            # Fertilizer cost per kg (varies by method)
            cost_multiplier = {
                'Broadcast': 1.0,
                'Band': 1.2,
                'Foliar': 1.5,
                'Fertigation': 1.1
            }
            base_cost = 2.50  # $ per kg
            fertilizer_cost = base_cost * cost_multiplier.get(application_method, 1.0)
            
            # Timing efficiency factors
            timing_efficiency = {
                'Pre-plant': 0.8,
                'At-plant': 1.0,
                'Side-dress': 0.9,
                'Post-harvest': 0.6
            }
            efficiency_factor = timing_efficiency.get(timing, 1.0)
            
            # Optimize allocation using linear programming approach
            allocations = {}
            total_cost = 0
            
            for field in fields:
                # Calculate nutrient requirement in NPK units
                area = field['area']
                
                # Soil test adjustment
                soil_multiplier = {'low': 1.2, 'medium': 1.0, 'high': 0.8}[field['soil_test']]
                
                # Calculate fertilizer needed (kg/ha * area * soil adjustment)
                base_fertilizer_needed = ((field['n_need'] / n_ratio) * area * 
                                        soil_multiplier * efficiency_factor)
                
                # Budget constraint
                max_fertilizer_affordable = fertilizer_budget / (len(fields) * fertilizer_cost)
                fertilizer_amount = min(base_fertilizer_needed, max_fertilizer_affordable)
                
                cost = fertilizer_amount * fertilizer_cost
                
                # Calculate ROI estimate
                yield_increase = min(20, fertilizer_amount * 0.15)  # Max 20% increase
                roi = (yield_increase * area * 300) / cost if cost > 0 else 0  # Assume $300/ton value
                
                allocations[field['name']] = {
                    'amount': round(fertilizer_amount, 1),
                    'cost': round(cost, 2),
                    'roi': round(roi, 1),
                    'n_content': round(fertilizer_amount * n_ratio / 100, 1),
                    'p_content': round(fertilizer_amount * p_ratio / 100, 1),
                    'k_content': round(fertilizer_amount * k_ratio / 100, 1)
                }
                
                total_cost += cost
            
            result = {
                'allocations': allocations,
                'total_budget': fertilizer_budget,
                'total_cost': round(total_cost, 2),
                'remaining_budget': round(fertilizer_budget - total_cost, 2),
                'npk_ratio': npk_ratio,
                'application_method': application_method,
                'timing': timing,
                'efficiency_factor': efficiency_factor,
                'optimization_date': datetime.now().isoformat()
            }
            
            # Save to history
            self.optimization_history.append({
                'type': 'fertilizer_distribution',
                'result': result,
                'timestamp': datetime.now().isoformat()
            })
            self.save_optimization_data()
            
            return result
            
        except Exception as e:
            print(f"Error in fertilizer optimization: {e}")
            return None
    
    def optimize_labor_allocation(self, total_workers, hours_per_day, hourly_wage, skill_levels):
        """
        Optimize labor allocation across tasks using priority-based scheduling
        """
        try:
            # Define typical farm tasks with requirements
            tasks = [
                {'name': 'Planting', 'priority': 9, 'hours_needed': 16, 'skill_required': 'Intermediate', 'urgency': 'High'},
                {'name': 'Irrigation Management', 'priority': 8, 'hours_needed': 4, 'skill_required': 'Beginner', 'urgency': 'High'},
                {'name': 'Fertilizer Application', 'priority': 7, 'hours_needed': 8, 'skill_required': 'Intermediate', 'urgency': 'Medium'},
                {'name': 'Pest Control', 'priority': 8, 'hours_needed': 6, 'skill_required': 'Advanced', 'urgency': 'High'},
                {'name': 'Harvesting', 'priority': 10, 'hours_needed': 24, 'skill_required': 'Intermediate', 'urgency': 'Critical'},
                {'name': 'Equipment Maintenance', 'priority': 5, 'hours_needed': 8, 'skill_required': 'Specialist', 'urgency': 'Low'},
                {'name': 'Soil Testing', 'priority': 6, 'hours_needed': 4, 'skill_required': 'Advanced', 'urgency': 'Medium'},
                {'name': 'Field Preparation', 'priority': 7, 'hours_needed': 12, 'skill_required': 'Intermediate', 'urgency': 'Medium'}
            ]
            
            # Worker skill distribution
            skill_distribution = {
                'Beginner': 0.3,
                'Intermediate': 0.4,
                'Advanced': 0.2,
                'Specialist': 0.1
            }
            
            # Calculate available workers by skill
            available_workers = {}
            for skill in skill_levels:
                available_workers[skill] = int(total_workers * skill_distribution.get(skill, 0.25))
            
            # Sort tasks by priority and urgency
            urgency_weight = {'Critical': 4, 'High': 3, 'Medium': 2, 'Low': 1}
            tasks.sort(key=lambda x: (x['priority'] + urgency_weight[x['urgency']]), reverse=True)
            
            # Allocate workers using greedy approach with constraints
            schedule = []
            total_hours_allocated = 0
            daily_capacity = total_workers * hours_per_day
            
            for task in tasks:
                skill_needed = task['skill_required']
                hours_needed = task['hours_needed']
                
                if skill_needed in available_workers and available_workers[skill_needed] > 0:
                    # Calculate workers needed for this task
                    workers_needed = max(1, min(available_workers[skill_needed], 
                                               int(np.ceil(hours_needed / hours_per_day))))
                    
                    # Check if we have capacity
                    if total_hours_allocated + hours_needed <= daily_capacity:
                        days_needed = max(1, int(np.ceil(hours_needed / (workers_needed * hours_per_day))))
                        
                        schedule.append({
                            'task': task['name'],
                            'workers_assigned': workers_needed,
                            'hours_per_worker': min(hours_per_day, hours_needed / workers_needed),
                            'total_hours': hours_needed,
                            'days_required': days_needed,
                            'skill_level': skill_needed,
                            'priority': task['priority'],
                            'cost': hours_needed * hourly_wage
                        })
                        
                        available_workers[skill_needed] -= workers_needed
                        total_hours_allocated += hours_needed
            
            # Calculate metrics
            total_cost = sum(item['cost'] for item in schedule)
            efficiency = (total_hours_allocated / daily_capacity) * 100 if daily_capacity > 0 else 0
            utilization = (sum(item['workers_assigned'] for item in schedule) / total_workers) * 100
            
            result = {
                'schedule': schedule,
                'total_cost': round(total_cost, 2),
                'total_hours': total_hours_allocated,
                'efficiency': round(efficiency, 1),
                'utilization': round(utilization, 1),
                'workers_available': total_workers,
                'daily_capacity': daily_capacity,
                'optimization_date': datetime.now().isoformat()
            }
            
            # Save to history
            self.optimization_history.append({
                'type': 'labor_allocation',
                'result': result,
                'timestamp': datetime.now().isoformat()
            })
            self.save_optimization_data()
            
            return result
            
        except Exception as e:
            print(f"Error in labor optimization: {e}")
            return None
    
    def get_optimization_history(self, optimization_type=None):
        """Get optimization history"""
        try:
            if optimization_type:
                return [opt for opt in self.optimization_history if opt['type'] == optimization_type]
            return self.optimization_history
        except Exception as e:
            print(f"Error getting optimization history: {e}")
            return []
    
    def calculate_resource_efficiency_score(self, water_usage, fertilizer_usage, labor_hours):
        """
        Calculate overall resource efficiency score
        """
        try:
            # Benchmark values for comparison (per hectare)
            benchmark_water = 5000  # L/ha
            benchmark_fertilizer = 200  # kg/ha
            benchmark_labor = 50  # hours/ha
            
            # Calculate efficiency scores (higher is better)
            water_efficiency = max(0, min(100, (benchmark_water / max(1, water_usage)) * 100))
            fertilizer_efficiency = max(0, min(100, (benchmark_fertilizer / max(1, fertilizer_usage)) * 100))
            labor_efficiency = max(0, min(100, (benchmark_labor / max(1, labor_hours)) * 100))
            
            # Weighted average
            overall_score = (water_efficiency * 0.4 + fertilizer_efficiency * 0.35 + labor_efficiency * 0.25)
            
            return {
                'overall_score': round(overall_score, 1),
                'water_efficiency': round(water_efficiency, 1),
                'fertilizer_efficiency': round(fertilizer_efficiency, 1),
                'labor_efficiency': round(labor_efficiency, 1),
                'benchmarks': {
                    'water': benchmark_water,
                    'fertilizer': benchmark_fertilizer,
                    'labor': benchmark_labor
                }
            }
            
        except Exception as e:
            print(f"Error calculating efficiency score: {e}")
            return None
