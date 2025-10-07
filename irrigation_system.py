import json
import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from typing import Dict, List, Any

class IrrigationSystem:
    def __init__(self):
        self.irrigation_schedules = []
        self.zone_status = {}
        self.water_usage_history = []
        self.system_settings = {
            'default_pressure': 25,  # PSI
            'max_flow_rate': 500,    # L/min
            'system_efficiency': 0.85
        }
        self.load_system_data()
        self.initialize_zones()
    
    def load_system_data(self):
        """Load irrigation system data from storage"""
        try:
            if os.path.exists('irrigation_data.json'):
                with open('irrigation_data.json', 'r') as f:
                    data = json.load(f)
                    self.irrigation_schedules = data.get('schedules', [])
                    self.zone_status = data.get('zone_status', {})
                    self.water_usage_history = data.get('usage_history', [])
                    self.system_settings.update(data.get('settings', {}))
        except Exception as e:
            print(f"Error loading irrigation data: {e}")
    
    def save_system_data(self):
        """Save irrigation system data to storage"""
        try:
            data = {
                'schedules': self.irrigation_schedules,
                'zone_status': self.zone_status,
                'usage_history': self.water_usage_history,
                'settings': self.system_settings
            }
            with open('irrigation_data.json', 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving irrigation data: {e}")
    
    def initialize_zones(self):
        """Initialize irrigation zones with default status"""
        if not self.zone_status:
            zones = [
                {'zone_id': 'Zone 1', 'field_name': 'Field A', 'crop_type': 'Wheat', 'area': 2.5},
                {'zone_id': 'Zone 2', 'field_name': 'Field B', 'crop_type': 'Corn', 'area': 1.8},
                {'zone_id': 'Zone 3', 'field_name': 'Field C', 'crop_type': 'Rice', 'area': 3.0},
                {'zone_id': 'Zone 4', 'field_name': 'Field D', 'crop_type': 'Tomatoes', 'area': 2.0},
                {'zone_id': 'Zone 5', 'field_name': 'Field E', 'crop_type': 'Soybeans', 'area': 1.5}
            ]
            
            for zone in zones:
                self.zone_status[zone['zone_id']] = {
                    'field_name': zone['field_name'],
                    'crop_type': zone['crop_type'],
                    'area': zone['area'],
                    'status': 'Inactive',
                    'soil_moisture': np.random.uniform(25, 40),
                    'last_irrigation': (datetime.now() - timedelta(hours=np.random.randint(1, 48))).isoformat(),
                    'duration': 0,
                    'water_used': 0,
                    'next_scheduled': None,
                    'irrigation_method': 'Drip',
                    'flow_rate': 50,  # L/min
                    'pressure': 25    # PSI
                }
    
    def get_current_status(self):
        """Get current irrigation system status"""
        try:
            active_zones = sum(1 for zone in self.zone_status.values() if zone['status'] == 'Active')
            total_flow_rate = sum(zone['flow_rate'] for zone in self.zone_status.values() 
                                if zone['status'] == 'Active')
            
            # Calculate daily usage
            today = datetime.now().date()
            daily_usage = 0
            for record in self.water_usage_history:
                if datetime.fromisoformat(record['timestamp']).date() == today:
                    daily_usage += record.get('water_used', 0)
            
            # Prepare zone information
            zones = []
            for zone_id, zone_data in self.zone_status.items():
                zones.append({
                    'zone_id': zone_id,
                    'field_name': zone_data['field_name'],
                    'status': zone_data['status'],
                    'soil_moisture': round(zone_data['soil_moisture'], 1),
                    'last_irrigation': zone_data['last_irrigation'],
                    'duration': zone_data['duration'],
                    'water_used': zone_data['water_used'],
                    'next_scheduled': zone_data['next_scheduled']
                })
            
            return {
                'active_zones': active_zones,
                'flow_rate': total_flow_rate,
                'pressure': self.system_settings['default_pressure'],
                'daily_usage': daily_usage,
                'zones': zones,
                'system_status': 'Online',
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting irrigation status: {e}")
            return None
    
    def schedule_irrigation(self, schedule_data):
        """Schedule irrigation for a zone"""
        try:
            schedule_id = f"schedule_{len(self.irrigation_schedules) + 1}"
            
            # Parse schedule data
            zone_id = schedule_data.get('zone_id', 'Zone 1')
            method = schedule_data.get('method', 'Drip')
            duration = schedule_data.get('duration', 30)
            start_time = schedule_data.get('start_time', '06:00')
            frequency = schedule_data.get('frequency', 'Daily')
            crop_type = schedule_data.get('crop_type', 'Wheat')
            
            # Calculate irrigation parameters
            irrigation_params = self._calculate_irrigation_parameters(schedule_data)
            
            # Create schedule entry
            schedule_entry = {
                'schedule_id': schedule_id,
                'zone_id': zone_id,
                'method': method,
                'duration': duration,
                'start_time': start_time,
                'frequency': frequency,
                'crop_type': crop_type,
                'soil_threshold': schedule_data.get('soil_threshold', 30),
                'weather_dependent': schedule_data.get('weather_dependent', True),
                'pressure': schedule_data.get('pressure', 25),
                'fertilizer_injection': schedule_data.get('fertilizer_injection', False),
                'estimated_water': irrigation_params['water_required'],
                'estimated_cost': irrigation_params['estimated_cost'],
                'efficiency_rating': irrigation_params['efficiency'],
                'created_date': datetime.now().isoformat(),
                'status': 'Active'
            }
            
            self.irrigation_schedules.append(schedule_entry)
            
            # Update zone next scheduled time
            next_run = self._calculate_next_irrigation_time(start_time, frequency)
            if zone_id in self.zone_status:
                self.zone_status[zone_id]['next_scheduled'] = next_run.isoformat()
            
            self.save_system_data()
            return schedule_id
            
        except Exception as e:
            print(f"Error scheduling irrigation: {e}")
            return None
    
    def _calculate_irrigation_parameters(self, schedule_data):
        """Calculate water requirements and costs for irrigation schedule"""
        try:
            duration = schedule_data.get('duration', 30)  # minutes
            method = schedule_data.get('method', 'Drip')
            crop_type = schedule_data.get('crop_type', 'Wheat')
            
            # Get zone area
            zone_id = schedule_data.get('zone_id', 'Zone 1')
            area = self.zone_status.get(zone_id, {}).get('area', 1.0)  # hectares
            
            # Method efficiency factors
            method_efficiency = {
                'Drip': 0.90,
                'Sprinkler': 0.75,
                'Flood': 0.60,
                'Micro-spray': 0.80
            }
            
            efficiency = method_efficiency.get(method, 0.75)
            
            # Crop water coefficients (liters per hectare per minute)
            crop_water_coeffs = {
                'Wheat': 15,
                'Corn': 18,
                'Rice': 25,
                'Soybeans': 14,
                'Tomatoes': 20,
                'Potatoes': 16
            }
            
            base_flow_rate = crop_water_coeffs.get(crop_type, 15)
            
            # Calculate water required
            water_required = duration * base_flow_rate * area / efficiency
            
            # Estimate cost (assume $0.002 per liter)
            water_cost_per_liter = 0.002
            estimated_cost = water_required * water_cost_per_liter
            
            # Add energy costs for pumping
            energy_cost = duration * 0.5  # $0.5 per minute of pumping
            estimated_cost += energy_cost
            
            return {
                'water_required': round(water_required, 0),
                'estimated_cost': round(estimated_cost, 2),
                'efficiency': round(efficiency * 100, 1)
            }
            
        except Exception as e:
            print(f"Error calculating irrigation parameters: {e}")
            return {
                'water_required': 500,
                'estimated_cost': 2.50,
                'efficiency': 75.0
            }
    
    def _calculate_next_irrigation_time(self, start_time, frequency):
        """Calculate next irrigation time based on frequency"""
        try:
            # Parse start time
            hour, minute = map(int, start_time.split(':'))
            
            # Calculate next occurrence
            now = datetime.now()
            next_irrigation = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If time has passed today, schedule for next occurrence
            if next_irrigation <= now:
                if frequency == 'Daily':
                    next_irrigation += timedelta(days=1)
                elif frequency == 'Every 2 days':
                    next_irrigation += timedelta(days=2)
                elif frequency == 'Every 3 days':
                    next_irrigation += timedelta(days=3)
                elif frequency == 'Weekly':
                    next_irrigation += timedelta(days=7)
            
            return next_irrigation
            
        except Exception as e:
            print(f"Error calculating next irrigation time: {e}")
            return datetime.now() + timedelta(hours=24)
    
    def start_irrigation(self, zone_id):
        """Start irrigation for a specific zone"""
        try:
            if zone_id not in self.zone_status:
                return False
            
            # Update zone status
            self.zone_status[zone_id]['status'] = 'Active'
            self.zone_status[zone_id]['duration'] = 0  # Will be updated as irrigation runs
            
            # Log irrigation start
            self.water_usage_history.append({
                'zone_id': zone_id,
                'action': 'start',
                'timestamp': datetime.now().isoformat(),
                'water_used': 0
            })
            
            self.save_system_data()
            return True
            
        except Exception as e:
            print(f"Error starting irrigation: {e}")
            return False
    
    def stop_irrigation(self, zone_id, water_used=None):
        """Stop irrigation for a specific zone"""
        try:
            if zone_id not in self.zone_status:
                return False
            
            # Calculate water used if not provided
            if water_used is None:
                duration = self.zone_status[zone_id]['duration']
                flow_rate = self.zone_status[zone_id]['flow_rate']
                water_used = duration * flow_rate
            
            # Update zone status
            self.zone_status[zone_id]['status'] = 'Inactive'
            self.zone_status[zone_id]['water_used'] += water_used
            self.zone_status[zone_id]['last_irrigation'] = datetime.now().isoformat()
            
            # Update soil moisture (simulate increase)
            current_moisture = self.zone_status[zone_id]['soil_moisture']
            area = self.zone_status[zone_id]['area']
            moisture_increase = min(15, water_used / (area * 100))  # Realistic increase
            self.zone_status[zone_id]['soil_moisture'] = min(50, current_moisture + moisture_increase)
            
            # Log irrigation stop
            self.water_usage_history.append({
                'zone_id': zone_id,
                'action': 'stop',
                'timestamp': datetime.now().isoformat(),
                'water_used': water_used
            })
            
            self.save_system_data()
            return True
            
        except Exception as e:
            print(f"Error stopping irrigation: {e}")
            return False
    
    def calculate_water_requirement(self, schedule_data):
        """Calculate detailed water requirement for irrigation schedule"""
        try:
            return self._calculate_irrigation_parameters(schedule_data)
        except Exception as e:
            print(f"Error calculating water requirement: {e}")
            return None
    
    def get_water_analytics(self):
        """Get water usage analytics and insights"""
        try:
            if not self.water_usage_history:
                return None
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame(self.water_usage_history)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            
            # Calculate monthly usage
            current_month = datetime.now().replace(day=1)
            monthly_data = df[df['timestamp'] >= current_month]
            monthly_usage = monthly_data['water_used'].sum()
            
            # Calculate daily average
            daily_usage = df.groupby('date')['water_used'].sum()
            daily_average = daily_usage.mean() if not daily_usage.empty else 0
            
            # Calculate efficiency score
            total_water_used = df['water_used'].sum()
            total_area = sum(zone['area'] for zone in self.zone_status.values())
            water_per_hectare = total_water_used / total_area if total_area > 0 else 0
            
            # Benchmark: 5000L/ha/month is average
            efficiency_score = max(0, min(100, (5000 - water_per_hectare) / 50))
            
            # Usage history for chart
            usage_history = []
            for date, usage in daily_usage.items():
                usage_history.append({
                    'date': date.isoformat(),
                    'water_used': usage
                })
            
            # Zone usage comparison
            zone_usage = []
            for zone_id, zone_data in self.zone_status.items():
                zone_total = df[df['zone_id'] == zone_id]['water_used'].sum()
                zone_usage.append({
                    'zone': zone_id,
                    'usage': zone_total
                })
            
            # Cost analysis
            water_cost_per_liter = 0.002
            monthly_cost = monthly_usage * water_cost_per_liter
            cost_per_hectare = monthly_cost / total_area if total_area > 0 else 0
            
            # Potential savings (if efficiency could be improved by 20%)
            potential_savings = monthly_cost * 0.20
            
            return {
                'monthly_usage': round(monthly_usage, 0),
                'daily_average': round(daily_average, 0),
                'efficiency_score': round(efficiency_score, 1),
                'usage_history': usage_history[-30:],  # Last 30 days
                'zone_usage': zone_usage,
                'cost_analysis': {
                    'monthly_cost': round(monthly_cost, 2),
                    'cost_per_hectare': round(cost_per_hectare, 2),
                    'potential_savings': round(potential_savings, 2)
                }
            }
            
        except Exception as e:
            print(f"Error getting water analytics: {e}")
            return None
    
    def optimize_irrigation_schedule(self, weather_forecast, soil_conditions):
        """Optimize irrigation schedules based on weather and soil conditions"""
        try:
            optimized_schedules = []
            
            for schedule in self.irrigation_schedules:
                if schedule['status'] != 'Active':
                    continue
                
                zone_id = schedule['zone_id']
                
                # Check soil moisture threshold
                current_moisture = self.zone_status.get(zone_id, {}).get('soil_moisture', 30)
                threshold = schedule.get('soil_threshold', 30)
                
                # Check weather conditions if weather-dependent
                skip_due_to_weather = False
                if schedule.get('weather_dependent', True) and weather_forecast:
                    # Skip if rain is predicted (>5mm in next 24 hours)
                    predicted_rain = sum(forecast.get('rainfall', 0) 
                                       for forecast in weather_forecast[:8])  # Next 24 hours (3-hour intervals)
                    if predicted_rain > 5:
                        skip_due_to_weather = True
                
                # Determine if irrigation is needed
                irrigation_needed = (current_moisture < threshold) and not skip_due_to_weather
                
                # Calculate adjusted duration based on conditions
                base_duration = schedule['duration']
                if current_moisture < threshold * 0.7:  # Very dry
                    adjusted_duration = base_duration * 1.2
                elif current_moisture > threshold * 0.9:  # Almost at threshold
                    adjusted_duration = base_duration * 0.8
                else:
                    adjusted_duration = base_duration
                
                optimized_schedule = schedule.copy()
                optimized_schedule.update({
                    'irrigation_needed': irrigation_needed,
                    'adjusted_duration': round(adjusted_duration, 0),
                    'reason': self._get_irrigation_reason(current_moisture, threshold, skip_due_to_weather),
                    'current_soil_moisture': round(current_moisture, 1),
                    'next_check': (datetime.now() + timedelta(hours=6)).isoformat()
                })
                
                optimized_schedules.append(optimized_schedule)
            
            return optimized_schedules
            
        except Exception as e:
            print(f"Error optimizing irrigation schedule: {e}")
            return []
    
    def _get_irrigation_reason(self, current_moisture, threshold, weather_skip):
        """Get reason for irrigation decision"""
        if weather_skip:
            return "Skipped due to predicted rainfall"
        elif current_moisture < threshold:
            return f"Soil moisture ({current_moisture:.1f}%) below threshold ({threshold}%)"
        else:
            return f"Soil moisture adequate ({current_moisture:.1f}%)"
    
    def simulate_moisture_depletion(self):
        """Simulate natural moisture depletion over time"""
        try:
            for zone_id, zone_data in self.zone_status.items():
                # Simulate moisture loss (1-3% per day depending on temperature and crop)
                current_moisture = zone_data['soil_moisture']
                
                # Different crops lose moisture at different rates
                crop_factors = {
                    'Wheat': 0.02, 'Corn': 0.03, 'Rice': 0.01,
                    'Soybeans': 0.02, 'Tomatoes': 0.035, 'Potatoes': 0.025
                }
                
                crop_type = zone_data.get('crop_type', 'Wheat')
                daily_loss = crop_factors.get(crop_type, 0.02) * 100  # Convert to percentage
                
                # Add random variation
                daily_loss *= np.random.uniform(0.8, 1.2)
                
                new_moisture = max(10, current_moisture - daily_loss)  # Minimum 10%
                zone_data['soil_moisture'] = new_moisture
            
            self.save_system_data()
            
        except Exception as e:
            print(f"Error simulating moisture depletion: {e}")
