import heapq
from datetime import datetime, timedelta
import json
import os
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import uuid

@dataclass
class Task:
    task_id: str
    task_name: str
    task_type: str
    field: str
    priority: str
    due_date: str
    hours: float
    description: str
    status: str = "Pending"
    created_date: str = ""
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if not self.created_date:
            self.created_date = datetime.now().isoformat()

class TaskScheduler:
    def __init__(self):
        self.task_queue = []  # Min-heap for priority queue
        self.tasks_dict = {}  # Dictionary for O(1) task lookup
        self.completed_tasks = []
        self.priority_values = {
            'Critical': 1,
            'High': 2, 
            'Medium': 3,
            'Low': 4
        }
        self.load_tasks()
    
    def load_tasks(self):
        """Load tasks from storage"""
        try:
            if os.path.exists('tasks_data.json'):
                with open('tasks_data.json', 'r') as f:
                    data = json.load(f)
                    
                    # Load active tasks
                    for task_data in data.get('active_tasks', []):
                        task = Task(**task_data)
                        self.tasks_dict[task.task_id] = task
                        priority_score = self._calculate_priority_score(task)
                        heapq.heappush(self.task_queue, (priority_score, task.task_id))
                    
                    # Load completed tasks
                    self.completed_tasks = data.get('completed_tasks', [])
        except Exception as e:
            print(f"Error loading tasks: {e}")
            self._initialize_default_tasks()
    
    def _initialize_default_tasks(self):
        """Initialize with some default tasks for demonstration"""
        default_tasks = [
            {
                'task_name': 'Morning Irrigation Check',
                'task_type': 'Irrigation',
                'field': 'Field A',
                'priority': 'High',
                'due_date': (datetime.now() + timedelta(hours=2)).isoformat(),
                'hours': 1.0,
                'description': 'Check soil moisture levels and irrigation system status'
            },
            {
                'task_name': 'Pest Control Spray',
                'task_type': 'Pest Control',
                'field': 'Field B', 
                'priority': 'Critical',
                'due_date': (datetime.now() + timedelta(hours=6)).isoformat(),
                'hours': 3.0,
                'description': 'Apply organic pesticide to control aphid infestation'
            },
            {
                'task_name': 'Soil Testing',
                'task_type': 'Soil Testing',
                'field': 'Field C',
                'priority': 'Medium',
                'due_date': (datetime.now() + timedelta(days=1)).isoformat(),
                'hours': 2.0,
                'description': 'Collect soil samples for NPK analysis'
            }
        ]
        
        for task_data in default_tasks:
            self.add_task(task_data)
    
    def save_tasks(self):
        """Save tasks to storage"""
        try:
            data = {
                'active_tasks': [asdict(task) for task in self.tasks_dict.values()],
                'completed_tasks': self.completed_tasks
            }
            
            with open('tasks_data.json', 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def add_task(self, task_data):
        """Add a new task to the priority queue"""
        try:
            task_id = str(uuid.uuid4())
            
            task = Task(
                task_id=task_id,
                task_name=task_data['task_name'],
                task_type=task_data['task_type'],
                field=task_data['field'],
                priority=task_data['priority'],
                due_date=task_data['due_date'],
                hours=task_data['hours'],
                description=task_data.get('description', ''),
                dependencies=task_data.get('dependencies', [])
            )
            
            self.tasks_dict[task_id] = task
            
            # Calculate priority score and add to heap
            priority_score = self._calculate_priority_score(task)
            heapq.heappush(self.task_queue, (priority_score, task_id))
            
            self.save_tasks()
            return task_id
            
        except Exception as e:
            print(f"Error adding task: {e}")
            return None
    
    def _calculate_priority_score(self, task):
        """
        Calculate priority score for task ordering in the heap
        Lower score = higher priority
        """
        try:
            # Base priority score
            priority_score = self.priority_values.get(task.priority, 3)
            
            # Time urgency factor
            due_date = datetime.fromisoformat(task.due_date.replace('Z', '+00:00').replace('+00:00', ''))
            hours_until_due = (due_date - datetime.now()).total_seconds() / 3600
            
            # Urgent tasks get lower scores (higher priority)
            if hours_until_due <= 2:
                urgency_factor = 0.1  # Very urgent
            elif hours_until_due <= 6:
                urgency_factor = 0.5  # Urgent
            elif hours_until_due <= 24:
                urgency_factor = 1.0  # Normal
            else:
                urgency_factor = 2.0  # Can wait
            
            # Task type importance
            type_importance = {
                'Pest Control': 0.8,
                'Irrigation': 0.9,
                'Harvesting': 0.7,
                'Planting': 0.8,
                'Fertilizing': 1.0,
                'Soil Testing': 1.2,
                'Equipment Maintenance': 1.3,
                'Weeding': 1.1
            }
            
            type_factor = type_importance.get(task.task_type, 1.0)
            
            # Final score calculation
            final_score = priority_score * urgency_factor * type_factor
            
            return final_score
            
        except Exception as e:
            print(f"Error calculating priority score: {e}")
            return 5.0  # Default medium priority
    
    def get_current_tasks(self):
        """Get current tasks sorted by priority"""
        try:
            # Rebuild heap to ensure correct ordering
            current_tasks = []
            temp_queue = []
            
            while self.task_queue:
                priority_score, task_id = heapq.heappop(self.task_queue)
                if task_id in self.tasks_dict:
                    task = self.tasks_dict[task_id]
                    if task.status == "Pending":
                        current_tasks.append({
                            'task_id': task.task_id,
                            'task_name': task.task_name,
                            'task_type': task.task_type,
                            'field': task.field,
                            'priority': task.priority,
                            'due_date': task.due_date,
                            'hours': task.hours,
                            'description': task.description,
                            'status': task.status,
                            'priority_score': priority_score
                        })
                    temp_queue.append((priority_score, task_id))
            
            # Restore the queue
            for item in temp_queue:
                heapq.heappush(self.task_queue, item)
            
            return current_tasks
            
        except Exception as e:
            print(f"Error getting current tasks: {e}")
            return []
    
    def get_today_tasks(self):
        """Get tasks due today"""
        try:
            today = datetime.now().date()
            today_tasks = []
            
            for task in self.tasks_dict.values():
                if task.status == "Pending":
                    due_date = datetime.fromisoformat(task.due_date.replace('Z', '+00:00').replace('+00:00', '')).date()
                    if due_date <= today:
                        today_tasks.append({
                            'task': task.task_name,
                            'field': task.field,
                            'priority': task.priority,
                            'hours': task.hours,
                            'type': task.task_type
                        })
            
            # Sort by priority
            priority_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
            today_tasks.sort(key=lambda x: priority_order.get(x['priority'], 3))
            
            return today_tasks
            
        except Exception as e:
            print(f"Error getting today's tasks: {e}")
            return []
    
    def complete_task(self, task_id):
        """Mark a task as completed"""
        try:
            if task_id in self.tasks_dict:
                task = self.tasks_dict[task_id]
                task.status = "Completed"
                
                # Add to completed tasks
                completed_task = asdict(task)
                completed_task['completed_date'] = datetime.now().isoformat()
                self.completed_tasks.append(completed_task)
                
                # Remove from active tasks
                del self.tasks_dict[task_id]
                
                # Rebuild task queue without this task
                self._rebuild_task_queue()
                
                self.save_tasks()
                return True
                
        except Exception as e:
            print(f"Error completing task: {e}")
            return False
    
    def _rebuild_task_queue(self):
        """Rebuild the priority queue"""
        try:
            self.task_queue = []
            for task_id, task in self.tasks_dict.items():
                if task.status == "Pending":
                    priority_score = self._calculate_priority_score(task)
                    heapq.heappush(self.task_queue, (priority_score, task_id))
        except Exception as e:
            print(f"Error rebuilding task queue: {e}")
    
    def optimize_schedule(self, optimization_params):
        """
        Optimize task schedule based on constraints and goals
        """
        try:
            period = optimization_params.get('period', 'This Week')
            constraints = optimization_params.get('constraints', [])
            goal = optimization_params.get('goal', 'Balance All')
            
            # Get tasks for optimization period
            if period == 'Today':
                end_date = datetime.now() + timedelta(days=1)
            elif period == 'This Week':
                end_date = datetime.now() + timedelta(days=7)
            elif period == 'This Month':
                end_date = datetime.now() + timedelta(days=30)
            else:  # Custom
                end_date = datetime.fromisoformat(optimization_params.get('end_date', 
                                                 (datetime.now() + timedelta(days=7)).isoformat()))
            
            # Get eligible tasks
            eligible_tasks = []
            for task in self.tasks_dict.values():
                if task.status == "Pending":
                    due_date = datetime.fromisoformat(task.due_date.replace('Z', '+00:00').replace('+00:00', ''))
                    if due_date <= end_date:
                        eligible_tasks.append(task)
            
            # Apply optimization based on goal
            if goal == "Minimize Time":
                # Sort by shortest duration first
                eligible_tasks.sort(key=lambda x: x.hours)
            elif goal == "Minimize Cost":
                # Estimate cost and sort by lowest cost
                eligible_tasks.sort(key=lambda x: x.hours * 25)  # Assuming $25/hour labor cost
            elif goal == "Maximize Efficiency":
                # Sort by priority and urgency
                eligible_tasks.sort(key=lambda x: self._calculate_priority_score(x))
            else:  # Balance All
                # Use weighted scoring
                for task in eligible_tasks:
                    priority_weight = self.priority_values.get(task.priority, 3)
                    time_weight = task.hours / 10  # Normalize hours
                    efficiency_weight = self._calculate_priority_score(task)
                    task.balance_score = (priority_weight + time_weight + efficiency_weight) / 3
                
                eligible_tasks.sort(key=lambda x: getattr(x, 'balance_score', 5))
            
            # Create optimized schedule
            schedule = []
            total_hours = 0
            current_date = datetime.now()
            
            # Resource constraints
            daily_labor_hours = 40  # Assume 5 workers * 8 hours
            weather_dependent_tasks = ['Planting', 'Harvesting', 'Pest Control']
            
            for task in eligible_tasks:
                # Check weather constraint
                if ('Weather Windows' in constraints and 
                    task.task_type in weather_dependent_tasks):
                    # Simple weather check - in production would integrate with weather service
                    weather_suitable = True  # Placeholder
                else:
                    weather_suitable = True
                
                # Check labor constraint
                if 'Labor Hours' in constraints:
                    if total_hours + task.hours > daily_labor_hours:
                        current_date += timedelta(days=1)
                        total_hours = 0
                
                if weather_suitable:
                    schedule.append({
                        'task_name': task.task_name,
                        'field': task.field,
                        'scheduled_date': current_date.strftime('%Y-%m-%d'),
                        'duration_hours': task.hours,
                        'priority': task.priority,
                        'task_type': task.task_type
                    })
                    
                    total_hours += task.hours
            
            # Calculate optimization metrics
            original_total_hours = sum(task.hours for task in eligible_tasks)
            scheduled_hours = sum(item['duration_hours'] for item in schedule)
            
            efficiency_gain = max(0, (original_total_hours - scheduled_hours) / original_total_hours * 100) if original_total_hours > 0 else 0
            cost_savings = (original_total_hours - scheduled_hours) * 25  # $25/hour
            
            result = {
                'schedule': schedule,
                'metrics': {
                    'total_hours': scheduled_hours,
                    'efficiency_gain': round(efficiency_gain, 1),
                    'cost_savings': round(cost_savings, 2),
                    'tasks_optimized': len(schedule)
                },
                'optimization_params': optimization_params,
                'optimization_date': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"Error optimizing schedule: {e}")
            return None
    
    def get_task_dependencies(self, task_id):
        """Get task dependencies"""
        try:
            if task_id in self.tasks_dict:
                return self.tasks_dict[task_id].dependencies
            return []
        except Exception:
            return []
    
    def update_task_priority(self, task_id, new_priority):
        """Update task priority and reorder queue"""
        try:
            if task_id in self.tasks_dict:
                self.tasks_dict[task_id].priority = new_priority
                self._rebuild_task_queue()
                self.save_tasks()
                return True
            return False
        except Exception as e:
            print(f"Error updating task priority: {e}")
            return False
