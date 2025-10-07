import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import json
import os
import pickle

class YieldPredictor:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.historical_yields = []
        self.feature_importance = {}
        self.load_models()
        self.load_historical_data()
    
    def load_models(self):
        """Load pre-trained models or initialize new ones"""
        try:
            if os.path.exists('yield_models.pkl'):
                with open('yield_models.pkl', 'rb') as f:
                    model_data = pickle.load(f)
                    self.models = model_data.get('models', {})
                    self.scalers = model_data.get('scalers', {})
                    self.feature_importance = model_data.get('feature_importance', {})
        except Exception as e:
            print(f"Error loading models: {e}")
        
        # Initialize default models for each crop type
        crop_types = ['Wheat', 'Corn', 'Rice', 'Soybeans', 'Tomatoes', 'Potatoes']
        for crop in crop_types:
            if crop not in self.models:
                self.models[crop] = RandomForestRegressor(
                    n_estimators=100,
                    random_state=42,
                    max_depth=10
                )
                self.scalers[crop] = StandardScaler()
    
    def load_historical_data(self):
        """Load historical yield data"""
        try:
            if os.path.exists('historical_yields.json'):
                with open('historical_yields.json', 'r') as f:
                    self.historical_yields = json.load(f)
            else:
                self.historical_yields = self._generate_historical_data()
                self.save_historical_data()
        except Exception as e:
            print(f"Error loading historical data: {e}")
            self.historical_yields = self._generate_historical_data()
    
    def save_models(self):
        """Save trained models"""
        try:
            model_data = {
                'models': self.models,
                'scalers': self.scalers,
                'feature_importance': self.feature_importance
            }
            with open('yield_models.pkl', 'wb') as f:
                pickle.dump(model_data, f)
        except Exception as e:
            print(f"Error saving models: {e}")
    
    def save_historical_data(self):
        """Save historical yield data"""
        try:
            with open('historical_yields.json', 'w') as f:
                json.dump(self.historical_yields, f, indent=2)
        except Exception as e:
            print(f"Error saving historical data: {e}")
    
    def _generate_historical_data(self):
        """Generate synthetic historical yield data for training"""
        historical_data = []
        crop_types = ['Wheat', 'Corn', 'Rice', 'Soybeans', 'Tomatoes', 'Potatoes']
        
        # Base yields for different crops (tons/ha)
        base_yields = {
            'Wheat': 3.5, 'Corn': 5.5, 'Rice': 4.0, 
            'Soybeans': 2.8, 'Tomatoes': 40.0, 'Potatoes': 25.0
        }
        
        # Generate 5 years of data
        for year in range(2019, 2024):
            for crop in crop_types:
                # Generate multiple records per crop per year
                for field_id in range(1, 6):  # 5 fields per crop
                    # Random weather conditions
                    avg_temp = np.random.normal(22, 5)
                    total_rainfall = np.random.normal(600, 150)
                    humidity = np.random.uniform(40, 80)
                    
                    # Random soil conditions
                    soil_quality = np.random.randint(5, 10)
                    ph_level = np.random.normal(6.5, 0.5)
                    organic_matter = np.random.normal(3.5, 1.0)
                    
                    # Random management practices
                    irrigation = np.random.choice([0, 1], p=[0.3, 0.7])
                    fertilizer_amount = np.random.normal(150, 30)
                    pest_control = np.random.randint(1, 4)
                    
                    # Calculate yield with some realistic relationships
                    base_yield = base_yields[crop]
                    
                    # Weather effects
                    temp_factor = 1.0 - abs(avg_temp - 25) * 0.02  # Optimal around 25°C
                    rain_factor = min(1.2, max(0.6, total_rainfall / 500))
                    
                    # Soil effects
                    soil_factor = soil_quality / 10
                    ph_factor = 1.0 - abs(ph_level - 6.5) * 0.1
                    om_factor = min(1.2, organic_matter / 3.0)
                    
                    # Management effects
                    irrigation_factor = 1.15 if irrigation else 1.0
                    fertilizer_factor = min(1.2, max(0.8, fertilizer_amount / 150))
                    pest_factor = 1.0 + (pest_control - 1) * 0.05
                    
                    # Calculate final yield
                    yield_value = (base_yield * temp_factor * rain_factor * 
                                 soil_factor * ph_factor * om_factor * 
                                 irrigation_factor * fertilizer_factor * pest_factor)
                    
                    # Add some random noise
                    yield_value *= np.random.normal(1.0, 0.1)
                    yield_value = max(0.1, yield_value)  # Ensure positive yield
                    
                    historical_data.append({
                        'year': year,
                        'crop_type': crop,
                        'field_id': f'field_{field_id}',
                        'yield': round(yield_value, 2),
                        'area': np.random.uniform(1.0, 3.0),
                        'avg_temperature': round(avg_temp, 1),
                        'total_rainfall': round(total_rainfall, 1),
                        'humidity': round(humidity, 1),
                        'soil_quality': soil_quality,
                        'ph_level': round(ph_level, 2),
                        'organic_matter': round(organic_matter, 2),
                        'irrigation': irrigation,
                        'fertilizer_amount': round(fertilizer_amount, 1),
                        'pest_control_level': pest_control
                    })
        
        return historical_data
    
    def train_models(self):
        """Train yield prediction models using historical data"""
        try:
            if not self.historical_yields:
                return
            
            df = pd.DataFrame(self.historical_yields)
            
            # Train a model for each crop type
            for crop_type in df['crop_type'].unique():
                crop_data = df[df['crop_type'] == crop_type].copy()
                
                if len(crop_data) < 10:  # Need minimum data for training
                    continue
                
                # Prepare features
                feature_columns = [
                    'avg_temperature', 'total_rainfall', 'humidity',
                    'soil_quality', 'ph_level', 'organic_matter',
                    'irrigation', 'fertilizer_amount', 'pest_control_level'
                ]
                
                X = crop_data[feature_columns].values
                y = crop_data['yield'].values
                
                # Scale features
                X_scaled = self.scalers[crop_type].fit_transform(X)
                
                # Split data
                X_train, X_test, y_train, y_test = train_test_split(
                    X_scaled, y, test_size=0.2, random_state=42
                )
                
                # Train model
                self.models[crop_type].fit(X_train, y_train)
                
                # Calculate feature importance
                self.feature_importance[crop_type] = dict(
                    zip(feature_columns, self.models[crop_type].feature_importances_)
                )
                
                print(f"Trained model for {crop_type}")
            
            self.save_models()
            
        except Exception as e:
            print(f"Error training models: {e}")
    
    def predict_yield(self, prediction_params):
        """Predict yield based on input parameters"""
        try:
            crop_type = prediction_params.get('crop_type', 'Wheat')
            
            # If model hasn't been trained for this crop, train all models
            if crop_type not in self.models:
                self.train_models()
            
            # Extract features
            features = [
                prediction_params.get('average_temperature', 22),
                prediction_params.get('expected_rainfall', 500),
                65,  # Default humidity
                prediction_params.get('soil_quality', 7),
                6.5,  # Default pH
                3.5,  # Default organic matter
                1 if prediction_params.get('irrigation_available', True) else 0,
                150,  # Default fertilizer amount
                self._map_pest_control_level(prediction_params.get('pest_control_level', 'Basic'))
            ]
            
            # Scale features
            features_scaled = self.scalers[crop_type].transform([features])
            
            # Make prediction
            predicted_yield_per_ha = self.models[crop_type].predict(features_scaled)[0]
            
            # Calculate total yield
            field_area = prediction_params.get('field_area', 1.0)
            total_yield = predicted_yield_per_ha * field_area
            
            # Calculate confidence based on feature similarity to training data
            confidence = self._calculate_prediction_confidence(crop_type, features)
            
            # Get market price estimate
            market_prices = {
                'Wheat': 250, 'Corn': 200, 'Rice': 400,
                'Soybeans': 500, 'Tomatoes': 800, 'Potatoes': 300
            }
            market_price = market_prices.get(crop_type, 300)
            
            # Analyze yield factors
            yield_factors = self._analyze_yield_factors(crop_type, features)
            
            # Generate improvement suggestions
            improvement_suggestions = self._generate_improvement_suggestions(
                crop_type, prediction_params, predicted_yield_per_ha
            )
            
            result = {
                'predicted_yield': round(total_yield, 2),
                'yield_per_hectare': round(predicted_yield_per_ha, 2),
                'confidence': round(confidence, 1),
                'market_price': market_price,
                'crop_type': crop_type,
                'field_area': field_area,
                'yield_factors': yield_factors,
                'improvement_suggestions': improvement_suggestions,
                'prediction_date': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"Error predicting yield: {e}")
            return self._get_default_prediction(prediction_params)
    
    def _map_pest_control_level(self, level):
        """Map pest control level to numeric value"""
        mapping = {
            'None': 1,
            'Basic': 2,
            'Intermediate': 3,
            'Advanced': 4
        }
        return mapping.get(level, 2)
    
    def _calculate_prediction_confidence(self, crop_type, features):
        """Calculate confidence level for prediction"""
        try:
            if not self.historical_yields:
                return 70.0
            
            # Simple confidence calculation based on feature ranges
            df = pd.DataFrame(self.historical_yields)
            crop_data = df[df['crop_type'] == crop_type]
            
            if crop_data.empty:
                return 60.0
            
            # Check if features are within typical ranges
            feature_names = [
                'avg_temperature', 'total_rainfall', 'humidity',
                'soil_quality', 'ph_level', 'organic_matter',
                'irrigation', 'fertilizer_amount', 'pest_control_level'
            ]
            
            confidence_score = 100.0
            
            for i, feature_name in enumerate(feature_names):
                if feature_name in crop_data.columns:
                    feature_min = crop_data[feature_name].min()
                    feature_max = crop_data[feature_name].max()
                    feature_value = features[i]
                    
                    if feature_value < feature_min or feature_value > feature_max:
                        confidence_score -= 10  # Reduce confidence for out-of-range features
            
            return max(50.0, min(95.0, confidence_score))
            
        except Exception:
            return 75.0
    
    def _analyze_yield_factors(self, crop_type, features):
        """Analyze factors affecting yield prediction"""
        try:
            if crop_type not in self.feature_importance:
                return []
            
            feature_names = [
                'avg_temperature', 'total_rainfall', 'humidity',
                'soil_quality', 'ph_level', 'organic_matter',
                'irrigation', 'fertilizer_amount', 'pest_control_level'
            ]
            
            # Get feature importance
            importance_dict = self.feature_importance[crop_type]
            
            # Create yield factors with impact assessment
            yield_factors = []
            
            for i, feature_name in enumerate(feature_names):
                importance = importance_dict.get(feature_name, 0) * 100
                feature_value = features[i]
                
                # Assess impact
                if feature_name == 'avg_temperature':
                    optimal_temp = 25
                    impact = max(0, 100 - abs(feature_value - optimal_temp) * 5)
                elif feature_name == 'total_rainfall':
                    optimal_rainfall = 600
                    impact = max(0, 100 - abs(feature_value - optimal_rainfall) / 10)
                elif feature_name == 'soil_quality':
                    impact = feature_value * 10
                elif feature_name == 'irrigation':
                    impact = 100 if feature_value == 1 else 60
                else:
                    impact = 70  # Default neutral impact
                
                yield_factors.append({
                    'factor': feature_name.replace('_', ' ').title(),
                    'impact': round(impact, 1),
                    'importance': round(importance, 1)
                })
            
            # Sort by importance
            yield_factors.sort(key=lambda x: x['importance'], reverse=True)
            
            return yield_factors[:5]  # Return top 5 factors
            
        except Exception as e:
            print(f"Error analyzing yield factors: {e}")
            return []
    
    def _generate_improvement_suggestions(self, crop_type, params, predicted_yield):
        """Generate suggestions for yield improvement"""
        try:
            suggestions = []
            
            # Temperature optimization
            temp = params.get('average_temperature', 22)
            if temp < 18:
                suggestions.append("Consider using row covers or greenhouse protection to maintain optimal temperature")
            elif temp > 30:
                suggestions.append("Implement shade structures or cooling systems during peak heat periods")
            
            # Irrigation optimization
            if not params.get('irrigation_available', True):
                suggestions.append("Installing irrigation system could increase yield by 15-20%")
            
            # Soil quality improvements
            soil_quality = params.get('soil_quality', 7)
            if soil_quality < 7:
                suggestions.append("Improve soil quality through organic matter addition and proper nutrient management")
            
            # Rainfall considerations
            rainfall = params.get('expected_rainfall', 500)
            if rainfall < 400:
                suggestions.append("Implement water conservation techniques like mulching to maximize rainfall effectiveness")
            elif rainfall > 800:
                suggestions.append("Ensure proper drainage to prevent waterlogging and root diseases")
            
            # Pest control optimization
            pest_level = params.get('pest_control_level', 'Basic')
            if pest_level in ['None', 'Basic']:
                suggestions.append("Upgrade pest management strategy to integrated pest management for better yields")
            
            # Crop-specific suggestions
            crop_suggestions = {
                'Wheat': ["Consider split nitrogen application for better grain protein content"],
                'Corn': ["Ensure adequate potassium availability during grain filling stage"],
                'Rice': ["Maintain proper water depth management throughout growing season"],
                'Tomatoes': ["Implement proper pruning and support systems for higher yields"],
                'Potatoes': ["Hill soil properly around plants to maximize tuber development"]
            }
            
            if crop_type in crop_suggestions:
                suggestions.extend(crop_suggestions[crop_type])
            
            return suggestions[:5]  # Return top 5 suggestions
            
        except Exception as e:
            print(f"Error generating suggestions: {e}")
            return ["Regular monitoring and optimal management practices recommended"]
    
    def get_historical_yields(self):
        """Get historical yield data as DataFrame"""
        try:
            if self.historical_yields:
                df = pd.DataFrame(self.historical_yields)
                return df
            else:
                return pd.DataFrame()
        except Exception as e:
            print(f"Error getting historical yields: {e}")
            return pd.DataFrame()
    
    def _get_default_prediction(self, prediction_params):
        """Provide default prediction when model fails"""
        crop_type = prediction_params.get('crop_type', 'Wheat')
        field_area = prediction_params.get('field_area', 1.0)
        
        # Default yields per hectare
        default_yields = {
            'Wheat': 3.5, 'Corn': 5.5, 'Rice': 4.0,
            'Soybeans': 2.8, 'Tomatoes': 40.0, 'Potatoes': 25.0
        }
        
        default_prices = {
            'Wheat': 250, 'Corn': 200, 'Rice': 400,
            'Soybeans': 500, 'Tomatoes': 800, 'Potatoes': 300
        }
        
        yield_per_ha = default_yields.get(crop_type, 3.0)
        total_yield = yield_per_ha * field_area
        market_price = default_prices.get(crop_type, 300)
        
        return {
            'predicted_yield': round(total_yield, 2),
            'yield_per_hectare': round(yield_per_ha, 2),
            'confidence': 60.0,
            'market_price': market_price,
            'crop_type': crop_type,
            'field_area': field_area,
            'yield_factors': [],
            'improvement_suggestions': [
                "Implement precision farming techniques",
                "Optimize irrigation and nutrient management",
                "Regular soil testing and amendments",
                "Integrated pest and disease management"
            ],
            'prediction_date': datetime.now().isoformat()
        }
    
    def add_actual_yield_data(self, yield_data):
        """Add actual yield data for model improvement"""
        try:
            # Add to historical data
            yield_record = {
                'year': datetime.now().year,
                'crop_type': yield_data.get('crop_type'),
                'field_id': yield_data.get('field_id', 'field_1'),
                'yield': yield_data.get('actual_yield'),
                'area': yield_data.get('area', 1.0),
                'avg_temperature': yield_data.get('avg_temperature', 22),
                'total_rainfall': yield_data.get('total_rainfall', 500),
                'humidity': yield_data.get('humidity', 65),
                'soil_quality': yield_data.get('soil_quality', 7),
                'ph_level': yield_data.get('ph_level', 6.5),
                'organic_matter': yield_data.get('organic_matter', 3.5),
                'irrigation': 1 if yield_data.get('irrigation') else 0,
                'fertilizer_amount': yield_data.get('fertilizer_amount', 150),
                'pest_control_level': yield_data.get('pest_control_level', 2)
            }
            
            self.historical_yields.append(yield_record)
            self.save_historical_data()
            
            # Retrain model with new data
            self.train_models()
            
            return True
            
        except Exception as e:
            print(f"Error adding yield data: {e}")
            return False
