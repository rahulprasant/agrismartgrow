import json
import os
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from typing import Dict, List, Any
import requests

class PestManager:
    def __init__(self):
        self.pest_data = []
        self.treatment_schedules = []
        self.pest_alerts = []
        self.disease_database = self._initialize_disease_database()
        self.pest_database = self._initialize_pest_database()
        self.load_pest_data()
    
    def _initialize_disease_database(self):
        """Initialize disease database with common agricultural diseases"""
        return {
            'Wheat': {
                'Rust': {
                    'symptoms': ['Orange/yellow pustules on leaves', 'Premature leaf death'],
                    'conditions': ['High humidity (>80%)', 'Moderate temperatures (15-25°C)'],
                    'treatments': ['Fungicide application', 'Resistant varieties'],
                    'severity_factors': ['Leaf wetness duration', 'Temperature range']
                },
                'Powdery Mildew': {
                    'symptoms': ['White powdery coating on leaves', 'Stunted growth'],
                    'conditions': ['High humidity', 'Poor air circulation'],
                    'treatments': ['Sulfur-based fungicides', 'Improve ventilation'],
                    'severity_factors': ['Humidity level', 'Plant density']
                }
            },
            'Corn': {
                'Gray Leaf Spot': {
                    'symptoms': ['Gray rectangular lesions', 'Leaf blight'],
                    'conditions': ['Warm temperatures', 'High humidity', 'Poor drainage'],
                    'treatments': ['Crop rotation', 'Fungicide application'],
                    'severity_factors': ['Rainfall amount', 'Temperature consistency']
                },
                'Corn Borer': {
                    'symptoms': ['Holes in stalks', 'Broken tassels', 'Sawdust-like frass'],
                    'conditions': ['Warm weather', 'Dense plantings'],
                    'treatments': ['Bt corn varieties', 'Insecticide application'],
                    'severity_factors': ['Temperature accumulation', 'Plant maturity']
                }
            },
            'Rice': {
                'Rice Blast': {
                    'symptoms': ['Diamond-shaped lesions', 'Neck rot', 'Panicle blast'],
                    'conditions': ['High nitrogen', 'Wet conditions', 'Dense planting'],
                    'treatments': ['Resistant varieties', 'Balanced fertilization'],
                    'severity_factors': ['Nitrogen levels', 'Water management']
                },
                'Sheath Blight': {
                    'symptoms': ['Oval lesions on leaf sheaths', 'Lodging'],
                    'conditions': ['High humidity', 'Dense canopy'],
                    'treatments': ['Improve drainage', 'Reduce plant density'],
                    'severity_factors': ['Humidity duration', 'Canopy density']
                }
            },
            'Tomatoes': {
                'Late Blight': {
                    'symptoms': ['Dark lesions on leaves', 'White mold on undersides'],
                    'conditions': ['Cool wet weather', 'High humidity'],
                    'treatments': ['Copper fungicides', 'Improve air circulation'],
                    'severity_factors': ['Leaf wetness', 'Temperature range']
                },
                'Early Blight': {
                    'symptoms': ['Concentric ring spots', 'Yellowing leaves'],
                    'conditions': ['Warm humid conditions', 'Plant stress'],
                    'treatments': ['Preventive fungicides', 'Crop rotation'],
                    'severity_factors': ['Plant stress level', 'Previous infection history']
                }
            }
        }
    
    def _initialize_pest_database(self):
        """Initialize pest database with common agricultural pests"""
        return {
            'Aphids': {
                'crops_affected': ['Wheat', 'Corn', 'Soybeans', 'Tomatoes'],
                'symptoms': ['Curled leaves', 'Sticky honeydew', 'Yellowing'],
                'conditions': ['Warm weather', 'Nitrogen-rich plants'],
                'treatments': ['Insecticidal soap', 'Beneficial insects', 'Neem oil'],
                'monitoring': ['Yellow sticky traps', 'Visual inspection']
            },
            'Caterpillars': {
                'crops_affected': ['Corn', 'Tomatoes', 'Soybeans'],
                'symptoms': ['Holes in leaves', 'Frass deposits', 'Stem damage'],
                'conditions': ['Warm temperatures', 'Dense vegetation'],
                'treatments': ['Bt insecticides', 'Pheromone traps', 'Hand picking'],
                'monitoring': ['Egg mass inspection', 'Damage assessment']
            },
            'Beetles': {
                'crops_affected': ['Potatoes', 'Corn', 'Wheat'],
                'symptoms': ['Defoliation', 'Root damage', 'Tuber damage'],
                'conditions': ['Soil temperature >15°C', 'Crop emergence'],
                'treatments': ['Insecticide sprays', 'Crop rotation', 'Row covers'],
                'monitoring': ['Emergence traps', 'Plant inspection']
            },
            'Mites': {
                'crops_affected': ['Tomatoes', 'Soybeans', 'Corn'],
                'symptoms': ['Stippled leaves', 'Fine webbing', 'Bronzing'],
                'conditions': ['Hot dry weather', 'Dusty conditions'],
                'treatments': ['Miticides', 'Predatory mites', 'Water sprays'],
                'monitoring': ['Hand lens inspection', 'Tap sampling']
            },
            'Thrips': {
                'crops_affected': ['Tomatoes', 'Wheat', 'Rice'],
                'symptoms': ['Silver streaks on leaves', 'Black spots', 'Stunting'],
                'conditions': ['Warm dry weather', 'Wind dispersal'],
                'treatments': ['Blue sticky traps', 'Systemic insecticides'],
                'monitoring': ['Sticky trap counts', 'Flower inspection']
            }
        }
    
    def load_pest_data(self):
        """Load pest management data from storage"""
        try:
            if os.path.exists('pest_data.json'):
                with open('pest_data.json', 'r') as f:
                    data = json.load(f)
                    self.pest_data = data.get('pest_data', [])
                    self.treatment_schedules = data.get('treatment_schedules', [])
                    self.pest_alerts = data.get('pest_alerts', [])
            else:
                # Initialize with some sample data for demonstration
                self._initialize_sample_data()
        except Exception as e:
            print(f"Error loading pest data: {e}")
            self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample pest monitoring data"""
        sample_issues = [
            {
                'issue_id': 'pest_001',
                'pest_name': 'Aphids',
                'field_name': 'Field A',
                'crop_type': 'Wheat',
                'severity': 'Medium',
                'affected_area': 25,
                'population_level': 'Moderate',
                'first_detected': (datetime.now() - timedelta(days=3)).isoformat(),
                'weather_risk': 'Moderate',
                'description': 'Green aphids found on young wheat shoots',
                'treatment_recommendations': [
                    'Apply insecticidal soap spray',
                    'Release ladybugs for biological control',
                    'Monitor population levels daily'
                ]
            },
            {
                'issue_id': 'pest_002',
                'pest_name': 'Caterpillars',
                'field_name': 'Field B',
                'crop_type': 'Corn',
                'severity': 'High',
                'affected_area': 40,
                'population_level': 'High',
                'first_detected': (datetime.now() - timedelta(days=1)).isoformat(),
                'weather_risk': 'High',
                'description': 'Corn borer larvae causing significant stalk damage',
                'treatment_recommendations': [
                    'Apply Bt insecticide immediately',
                    'Consider pheromone trap installation',
                    'Inspect neighboring fields'
                ]
            }
        ]
        
        self.pest_data = sample_issues
    
    def save_pest_data(self):
        """Save pest management data to storage"""
        try:
            data = {
                'pest_data': self.pest_data,
                'treatment_schedules': self.treatment_schedules,
                'pest_alerts': self.pest_alerts
            }
            with open('pest_data.json', 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving pest data: {e}")
    
    def get_current_pest_status(self):
        """Get current pest status across all fields"""
        try:
            # Count alerts by severity
            alert_levels = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
            
            for issue in self.pest_data:
                severity = issue.get('severity', 'Medium').lower()
                if severity == 'severe' or severity == 'critical':
                    alert_levels['critical'] += 1
                elif severity == 'high':
                    alert_levels['high'] += 1
                elif severity == 'medium':
                    alert_levels['medium'] += 1
                else:
                    alert_levels['low'] += 1
            
            return {
                'alert_levels': alert_levels,
                'active_issues': self.pest_data,
                'total_issues': len(self.pest_data),
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting pest status: {e}")
            return None
    
    def schedule_treatment(self, treatment_data):
        """Schedule pest treatment"""
        try:
            treatment_id = f"treatment_{len(self.treatment_schedules) + 1}"
            
            treatment_record = {
                'treatment_id': treatment_id,
                'field_name': treatment_data.get('field_name'),
                'pest_type': treatment_data.get('pest_type'),
                'treatment_type': treatment_data.get('treatment_type'),
                'severity': treatment_data.get('severity'),
                'application_method': treatment_data.get('application_method'),
                'treatment_date': treatment_data.get('treatment_date'),
                'product_name': treatment_data.get('product_name'),
                'concentration': treatment_data.get('concentration'),
                'coverage_area': treatment_data.get('coverage_area'),
                'weather_conditions': treatment_data.get('weather_conditions', []),
                'ppe_required': treatment_data.get('ppe_required', []),
                're_entry_period': treatment_data.get('re_entry_period', 24),
                'notes': treatment_data.get('notes', ''),
                'status': 'Scheduled',
                'created_date': datetime.now().isoformat()
            }
            
            self.treatment_schedules.append(treatment_record)
            self.save_pest_data()
            
            return treatment_id
            
        except Exception as e:
            print(f"Error scheduling treatment: {e}")
            return None
    
    def estimate_treatment_cost(self, treatment_data):
        """Estimate cost of pest treatment"""
        try:
            coverage_area = treatment_data.get('coverage_area', 1.0)
            treatment_type = treatment_data.get('treatment_type', 'Chemical Spray')
            application_method = treatment_data.get('application_method', 'Ground Spray')
            
            # Base costs per hectare
            treatment_costs = {
                'Biological Control': 150,
                'Chemical Spray': 80,
                'Integrated Approach': 120,
                'Organic Treatment': 100,
                'Preventive Measure': 60
            }
            
            # Application method multipliers
            method_multipliers = {
                'Ground Spray': 1.0,
                'Aerial Application': 1.5,
                'Targeted Spot Treatment': 0.7,
                'Soil Application': 1.2,
                'Foliar Treatment': 0.9
            }
            
            base_cost = treatment_costs.get(treatment_type, 80)
            method_multiplier = method_multipliers.get(application_method, 1.0)
            
            total_cost = base_cost * coverage_area * method_multiplier
            cost_per_hectare = total_cost / coverage_area if coverage_area > 0 else total_cost
            
            # Estimate effectiveness based on treatment type and timing
            effectiveness = {
                'Biological Control': 85,
                'Chemical Spray': 95,
                'Integrated Approach': 90,
                'Organic Treatment': 75,
                'Preventive Measure': 80
            }.get(treatment_type, 80)
            
            return {
                'total_cost': round(total_cost, 2),
                'cost_per_hectare': round(cost_per_hectare, 2),
                'effectiveness': effectiveness
            }
            
        except Exception as e:
            print(f"Error estimating treatment cost: {e}")
            return None
    
    def get_current_alerts(self):
        """Get current pest and disease alerts"""
        try:
            # Generate weather-based alerts
            weather_alerts = self._generate_weather_alerts()
            
            # Generate disease pressure alerts
            disease_alerts = self._generate_disease_alerts()
            
            # Generate spray recommendations
            spray_recommendations = self._generate_spray_recommendations()
            
            return {
                'weather_alerts': weather_alerts,
                'disease_alerts': disease_alerts,
                'spray_recommendations': spray_recommendations,
                'generated_time': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting current alerts: {e}")
            return None
    
    def _generate_weather_alerts(self):
        """Generate weather-based risk alerts"""
        try:
            alerts = []
            
            # Simulate weather conditions for alert generation
            # In production, this would integrate with weather service
            current_temp = np.random.normal(22, 5)
            humidity = np.random.uniform(60, 90)
            rainfall_forecast = np.random.exponential(2)
            wind_speed = np.random.uniform(5, 20)
            
            # Temperature-based alerts
            if current_temp > 30:
                alerts.append({
                    'risk_level': 'High',
                    'message': f'High temperature ({current_temp:.1f}°C) increases pest activity and stress on crops',
                    'recommendation': 'Monitor for increased pest pressure, ensure adequate irrigation'
                })
            
            # Humidity-based alerts
            if humidity > 85:
                alerts.append({
                    'risk_level': 'High',
                    'message': f'Very high humidity ({humidity:.1f}%) creates ideal conditions for fungal diseases',
                    'recommendation': 'Apply preventive fungicides, improve air circulation'
                })
            
            # Rainfall alerts
            if rainfall_forecast > 15:
                alerts.append({
                    'risk_level': 'Medium',
                    'message': f'Heavy rain forecast ({rainfall_forecast:.1f}mm) may wash off treatments',
                    'recommendation': 'Delay spray applications, ensure proper drainage'
                })
            
            # Wind speed alerts
            if wind_speed > 15:
                alerts.append({
                    'risk_level': 'Medium',
                    'message': f'High wind speeds ({wind_speed:.1f} km/h) not suitable for spraying',
                    'recommendation': 'Postpone pesticide applications until wind subsides'
                })
            
            return alerts
            
        except Exception as e:
            print(f"Error generating weather alerts: {e}")
            return []
    
    def _generate_disease_alerts(self):
        """Generate disease pressure alerts"""
        try:
            alerts = []
            
            # Simulate disease pressure for different crops
            crops = ['Wheat', 'Corn', 'Rice', 'Tomatoes']
            
            for crop in crops:
                if crop in self.disease_database:
                    diseases = list(self.disease_database[crop].keys())
                    
                    # Randomly select a disease for alert (in production, would be based on actual conditions)
                    if np.random.random() < 0.3:  # 30% chance of disease alert
                        disease = np.random.choice(diseases)
                        disease_info = self.disease_database[crop][disease]
                        
                        risk_levels = ['Low', 'Medium', 'High']
                        risk_level = np.random.choice(risk_levels, p=[0.2, 0.5, 0.3])
                        
                        alerts.append({
                            'disease_name': disease,
                            'affected_crops': [crop],
                            'risk_level': risk_level,
                            'weather_factor': 'High humidity and moderate temperatures',
                            'recommended_action': disease_info['treatments'][0] if disease_info['treatments'] else 'Monitor closely',
                            'details': f"Conditions favor {disease.lower()} development. {', '.join(disease_info['symptoms'][:2])}"
                        })
            
            return alerts
            
        except Exception as e:
            print(f"Error generating disease alerts: {e}")
            return []
    
    def _generate_spray_recommendations(self):
        """Generate spray schedule recommendations"""
        try:
            recommendations = []
            
            # Generate recommendations for active pest issues
            for issue in self.pest_data:
                pest_name = issue.get('pest_name', 'Unknown')
                severity = issue.get('severity', 'Medium')
                field_name = issue.get('field_name', 'Unknown')
                
                if pest_name in self.pest_database:
                    pest_info = self.pest_database[pest_name]
                    
                    # Calculate optimal spray timing
                    optimal_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
                    
                    # Weather window (early morning or evening)
                    weather_window = '6:00-8:00 AM or 6:00-8:00 PM'
                    
                    # Spray type based on pest
                    spray_types = {
                        'Aphids': 'Insecticidal soap or systemic insecticide',
                        'Caterpillars': 'Bt insecticide',
                        'Beetles': 'Contact insecticide',
                        'Mites': 'Miticide or predatory mite release',
                        'Thrips': 'Systemic insecticide'
                    }
                    
                    spray_type = spray_types.get(pest_name, 'General insecticide')
                    
                    recommendations.append({
                        'target_pest': pest_name,
                        'field': field_name,
                        'optimal_date': optimal_date,
                        'weather_window': weather_window,
                        'spray_type': spray_type,
                        'application_rate': 'As per label instructions',
                        'wind_conditions': 'Wind speed < 10 km/h',
                        'temperature_range': '15-25°C optimal',
                        'urgency': severity
                    })
            
            return recommendations
            
        except Exception as e:
            print(f"Error generating spray recommendations: {e}")
            return []
    
    def monitor_pest_populations(self, field_id, pest_type, population_count):
        """Monitor and record pest population data"""
        try:
            monitoring_record = {
                'monitoring_id': f"monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'field_id': field_id,
                'pest_type': pest_type,
                'population_count': population_count,
                'monitoring_date': datetime.now().isoformat(),
                'monitoring_method': 'Visual inspection',
                'weather_conditions': {
                    'temperature': np.random.normal(22, 5),
                    'humidity': np.random.uniform(50, 90),
                    'wind_speed': np.random.uniform(0, 15)
                }
            }
            
            # Determine if population requires action
            action_thresholds = {
                'Aphids': 50,  # per plant
                'Caterpillars': 10,  # per m²
                'Beetles': 5,   # per plant
                'Mites': 100,   # per leaf
                'Thrips': 20    # per trap
            }
            
            threshold = action_thresholds.get(pest_type, 25)
            if population_count > threshold:
                monitoring_record['action_required'] = True
                monitoring_record['recommended_action'] = f"Population above threshold ({threshold}). Consider treatment."
            else:
                monitoring_record['action_required'] = False
                monitoring_record['recommended_action'] = "Continue monitoring."
            
            # Add to pest monitoring data
            if not hasattr(self, 'monitoring_data'):
                self.monitoring_data = []
            self.monitoring_data.append(monitoring_record)
            
            self.save_pest_data()
            return monitoring_record
            
        except Exception as e:
            print(f"Error monitoring pest populations: {e}")
            return None
    
    def get_treatment_history(self, field_id=None):
        """Get treatment history for analysis"""
        try:
            if field_id:
                return [treatment for treatment in self.treatment_schedules 
                       if treatment.get('field_name') == field_id]
            else:
                return self.treatment_schedules
                
        except Exception as e:
            print(f"Error getting treatment history: {e}")
            return []
    
    def calculate_pest_pressure_index(self, field_data):
        """Calculate overall pest pressure index for a field"""
        try:
            # Factors affecting pest pressure
            temperature = field_data.get('temperature', 22)
            humidity = field_data.get('humidity', 65)
            crop_stage = field_data.get('crop_stage', 'vegetative')  # vegetative, flowering, fruiting
            previous_treatments = field_data.get('previous_treatments', 0)
            beneficial_insects = field_data.get('beneficial_insects', False)
            
            # Base pressure score
            pressure_score = 50  # Neutral baseline
            
            # Temperature effects
            if 20 <= temperature <= 30:
                pressure_score += 20  # Optimal for most pests
            elif temperature > 35 or temperature < 10:
                pressure_score -= 10  # Extreme temperatures reduce pest activity
            
            # Humidity effects
            if humidity > 70:
                pressure_score += 15  # High humidity favors many pests
            elif humidity < 40:
                pressure_score -= 5   # Low humidity less favorable
            
            # Crop stage effects
            stage_effects = {
                'vegetative': 0,
                'flowering': 15,  # Attractive to many pests
                'fruiting': 20    # Highest pest pressure
            }
            pressure_score += stage_effects.get(crop_stage, 0)
            
            # Treatment history effects
            if previous_treatments > 2:
                pressure_score -= 10  # Regular treatments reduce pressure
            
            # Beneficial insects
            if beneficial_insects:
                pressure_score -= 15  # Natural predators help control
            
            # Ensure score is within bounds
            pressure_score = max(0, min(100, pressure_score))
            
            # Classify pressure level
            if pressure_score >= 80:
                pressure_level = 'Very High'
            elif pressure_score >= 60:
                pressure_level = 'High'
            elif pressure_score >= 40:
                pressure_level = 'Medium'
            elif pressure_score >= 20:
                pressure_level = 'Low'
            else:
                pressure_level = 'Very Low'
            
            return {
                'pressure_score': pressure_score,
                'pressure_level': pressure_level,
                'contributing_factors': {
                    'temperature': temperature,
                    'humidity': humidity,
                    'crop_stage': crop_stage,
                    'treatment_history': previous_treatments,
                    'beneficial_insects': beneficial_insects
                }
            }
            
        except Exception as e:
            print(f"Error calculating pest pressure index: {e}")
            return {'pressure_score': 50, 'pressure_level': 'Medium'}

