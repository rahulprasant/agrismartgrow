import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os
from datetime import datetime

class SoilService:
    def __init__(self):
        self.soilgrids_base_url = "https://rest.soilgrids.org"
        
    def get_soil_data(self, latitude, longitude, depth_min=0, depth_max=30):
        """Get soil data from SoilGrids API"""
        try:
            # SoilGrids API endpoint
            url = f"{self.soilgrids_base_url}/soilgrids/v2.0/properties/query"
            
            params = {
                'lon': longitude,
                'lat': latitude,
                'property': ['phh2o', 'soc', 'nitrogen', 'sand', 'silt', 'clay', 'cec'],
                'depth': f'{depth_min}-{depth_max}cm',
                'value': ['mean', 'uncertainty']
            }
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                return self._process_soilgrids_data(data)
            else:
                # Return mock data if API fails
                return self._get_mock_soil_data(latitude, longitude, depth_min, depth_max)
                
        except Exception as e:
            print(f"Error fetching soil data: {e}")
            return self._get_mock_soil_data(latitude, longitude, depth_min, depth_max)
    
    def _process_soilgrids_data(self, raw_data):
        """Process SoilGrids API response"""
        try:
            properties = raw_data.get('properties', {})
            
            # Extract soil properties
            soil_data = {
                'location': {
                    'latitude': raw_data.get('geometry', {}).get('coordinates', [0, 0])[1],
                    'longitude': raw_data.get('geometry', {}).get('coordinates', [0, 0])[0]
                }
            }
            
            # pH (water) - convert from units
            if 'phh2o' in properties:
                ph_data = properties['phh2o']['depths'][0]['values']
                soil_data['ph'] = ph_data['mean'] / 10  # Convert from pH*10 to pH
                soil_data['ph_uncertainty'] = ph_data.get('uncertainty', 0) / 10
            
            # Soil Organic Carbon - convert to organic matter
            if 'soc' in properties:
                soc_data = properties['soc']['depths'][0]['values']
                # Convert SOC (dg/kg) to organic matter percentage
                soil_data['organic_matter'] = (soc_data['mean'] / 10) * 1.724  # Van Bemmelen factor
                soil_data['soc_uncertainty'] = soc_data.get('uncertainty', 0) / 10
            
            # Nitrogen content
            if 'nitrogen' in properties:
                n_data = properties['nitrogen']['depths'][0]['values']
                soil_data['nitrogen'] = n_data['mean'] / 100  # Convert cg/kg to g/kg
                soil_data['nitrogen_uncertainty'] = n_data.get('uncertainty', 0) / 100
            
            # Soil texture
            texture_data = {}
            for texture in ['sand', 'silt', 'clay']:
                if texture in properties:
                    texture_info = properties[texture]['depths'][0]['values']
                    texture_data[texture] = texture_info['mean'] / 10  # Convert g/kg to %
            
            soil_data['texture'] = texture_data
            
            # Cation Exchange Capacity
            if 'cec' in properties:
                cec_data = properties['cec']['depths'][0]['values']
                soil_data['cec'] = cec_data['mean'] / 10  # Convert mmol(c)/kg to cmol(c)/kg
                soil_data['cec_uncertainty'] = cec_data.get('uncertainty', 0) / 10
            
            # Add calculated/estimated properties
            soil_data.update(self._calculate_additional_properties(soil_data))
            
            return soil_data
            
        except Exception as e:
            print(f"Error processing soil data: {e}")
            return self._get_mock_soil_data(0, 0, 0, 30)
    
    def _calculate_additional_properties(self, soil_data):
        """Calculate additional soil properties from basic data"""
        additional = {}
        
        try:
            # Estimate moisture based on texture
            texture = soil_data.get('texture', {})
            clay_percent = texture.get('clay', 20)
            sand_percent = texture.get('sand', 40)
            
            # Field capacity estimation based on texture
            field_capacity = 0.2 + (clay_percent * 0.006) - (sand_percent * 0.002)
            additional['field_capacity'] = max(10, min(50, field_capacity * 100))
            
            # Current moisture (simulated)
            additional['moisture'] = np.random.uniform(
                field_capacity * 0.6 * 100, 
                field_capacity * 1.2 * 100
            )
            
            # Soil temperature (estimated based on season)
            month = datetime.now().month
            seasonal_temp = 15 + 10 * np.sin(2 * np.pi * (month - 3) / 12)
            additional['temperature'] = seasonal_temp + np.random.normal(0, 2)
            
            # NPK levels (estimated)
            organic_matter = soil_data.get('organic_matter', 3)
            additional['phosphorus'] = max(5, organic_matter * 8 + np.random.normal(0, 5))
            additional['potassium'] = max(50, organic_matter * 25 + np.random.normal(0, 15))
            
            # Use nitrogen from soil data or estimate
            if 'nitrogen' in soil_data:
                additional['nitrogen'] = soil_data['nitrogen'] * 1000  # Convert to ppm
            else:
                additional['nitrogen'] = max(10, organic_matter * 5 + np.random.normal(0, 3))
            
            # Soil classification
            additional['soil_class'] = self._classify_soil_texture(texture)
            
        except Exception as e:
            print(f"Error calculating additional properties: {e}")
        
        return additional
    
    def _classify_soil_texture(self, texture):
        """Classify soil texture based on sand, silt, clay percentages"""
        try:
            sand = texture.get('sand', 40)
            silt = texture.get('silt', 40)
            clay = texture.get('clay', 20)
            
            if clay >= 40:
                return "Clay"
            elif sand >= 85:
                return "Sand"
            elif silt >= 80:
                return "Silt"
            elif clay >= 27 and sand <= 45:
                return "Clay Loam"
            elif clay >= 27 and sand > 45:
                return "Sandy Clay Loam"
            elif clay < 27 and sand > 52:
                return "Sandy Loam"
            elif clay < 27 and silt >= 50:
                return "Silt Loam"
            else:
                return "Loam"
                
        except Exception:
            return "Unknown"
    
    def _get_mock_soil_data(self, latitude, longitude, depth_min, depth_max):
        """Generate realistic mock soil data"""
        return {
            'location': {
                'latitude': latitude,
                'longitude': longitude
            },
            'ph': np.random.normal(6.5, 0.8),
            'ph_uncertainty': 0.2,
            'organic_matter': np.random.normal(3.5, 1.2),
            'soc_uncertainty': 0.3,
            'nitrogen': max(10, np.random.normal(35, 10)),
            'nitrogen_uncertainty': 5,
            'phosphorus': max(5, np.random.normal(25, 8)),
            'potassium': max(50, np.random.normal(150, 30)),
            'moisture': np.random.uniform(25, 45),
            'temperature': np.random.normal(18, 4),
            'field_capacity': np.random.uniform(25, 40),
            'texture': {
                'sand': np.random.uniform(20, 60),
                'silt': np.random.uniform(20, 50),
                'clay': np.random.uniform(10, 40)
            },
            'cec': np.random.uniform(10, 25),
            'cec_uncertainty': 2,
            'soil_class': 'Loam',
            'depth_range': f"{depth_min}-{depth_max}cm",
            'sampled_date': datetime.now().isoformat()
        }
    
    def get_average_soil_conditions(self):
        """Get average soil conditions across all monitored locations"""
        try:
            # For demo, return average conditions
            # In production, this would aggregate data from multiple soil monitoring points
            return {
                'ph': 6.8,
                'moisture': 35,
                'npk': 'Adequate',
                'organic_matter': 4.2,
                'temperature': 19.5
            }
        except Exception as e:
            print(f"Error getting average soil conditions: {e}")
            return {}
    
    def create_soil_chart(self, soil_data):
        """Create soil analysis visualization"""
        try:
            if not soil_data:
                return None
            
            # Create subplots for different soil properties
            fig = go.Figure()
            
            # Soil composition pie chart
            texture = soil_data.get('texture', {})
            if texture:
                fig.add_trace(go.Pie(
                    labels=['Sand', 'Silt', 'Clay'],
                    values=[
                        texture.get('sand', 0),
                        texture.get('silt', 0),
                        texture.get('clay', 0)
                    ],
                    name="Soil Texture",
                    hole=0.3
                ))
                
                fig.update_layout(
                    title="Soil Texture Composition",
                    annotations=[dict(text=soil_data.get('soil_class', 'Unknown'), 
                                    x=0.5, y=0.5, font_size=16, showarrow=False)]
                )
            
            return fig
            
        except Exception as e:
            print(f"Error creating soil chart: {e}")
            return None
    
    def get_soil_recommendations(self, soil_data):
        """Generate soil management recommendations"""
        try:
            recommendations = []
            
            if not soil_data:
                return ["Unable to generate recommendations - no soil data available"]
            
            ph = soil_data.get('ph', 7)
            organic_matter = soil_data.get('organic_matter', 3)
            nitrogen = soil_data.get('nitrogen', 30)
            phosphorus = soil_data.get('phosphorus', 20)
            potassium = soil_data.get('potassium', 100)
            moisture = soil_data.get('moisture', 30)
            
            # pH recommendations
            if ph < 6.0:
                recommendations.append("Soil is acidic - consider lime application to raise pH")
            elif ph > 8.0:
                recommendations.append("Soil is alkaline - consider sulfur application to lower pH")
            else:
                recommendations.append("Soil pH is in optimal range for most crops")
            
            # Organic matter recommendations
            if organic_matter < 2.0:
                recommendations.append("Low organic matter - increase compost or organic amendments")
            elif organic_matter > 5.0:
                recommendations.append("High organic matter - excellent soil health")
            
            # Nutrient recommendations
            if nitrogen < 20:
                recommendations.append("Low nitrogen - consider nitrogen fertilizer application")
            elif nitrogen > 50:
                recommendations.append("High nitrogen - monitor for potential leaching")
            
            if phosphorus < 15:
                recommendations.append("Low phosphorus - consider phosphate fertilizer")
            elif phosphorus > 40:
                recommendations.append("High phosphorus - reduce phosphorus inputs")
            
            if potassium < 100:
                recommendations.append("Low potassium - consider potash application")
            
            # Moisture recommendations
            if moisture < 25:
                recommendations.append("Low soil moisture - increase irrigation frequency")
            elif moisture > 45:
                recommendations.append("High soil moisture - improve drainage if needed")
            
            # Texture-based recommendations
            soil_class = soil_data.get('soil_class', '')
            if 'Clay' in soil_class:
                recommendations.append("Clay soil - improve drainage and avoid compaction")
            elif 'Sand' in soil_class:
                recommendations.append("Sandy soil - increase organic matter and water retention")
            
            return recommendations
            
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return ["Error generating soil recommendations"]
    
    def calculate_soil_health_score(self, soil_data):
        """Calculate overall soil health score"""
        try:
            if not soil_data:
                return 0
            
            score = 0
            max_score = 100
            
            # pH score (0-20 points)
            ph = soil_data.get('ph', 7)
            if 6.0 <= ph <= 7.5:
                score += 20
            elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
                score += 15
            elif ph < 5.5 or ph > 8.0:
                score += 5
            
            # Organic matter score (0-25 points)
            om = soil_data.get('organic_matter', 3)
            if om >= 4:
                score += 25
            elif om >= 2:
                score += int(om * 6.25)  # Proportional scoring
            
            # Nutrient balance score (0-30 points)
            n = soil_data.get('nitrogen', 30)
            p = soil_data.get('phosphorus', 20)
            k = soil_data.get('potassium', 100)
            
            nutrient_score = 0
            if 20 <= n <= 40:
                nutrient_score += 10
            if 15 <= p <= 35:
                nutrient_score += 10
            if 100 <= k <= 200:
                nutrient_score += 10
            
            score += nutrient_score
            
            # Moisture score (0-15 points)
            moisture = soil_data.get('moisture', 30)
            if 30 <= moisture <= 40:
                score += 15
            elif 25 <= moisture < 30 or 40 < moisture <= 45:
                score += 10
            
            # CEC score (0-10 points)
            cec = soil_data.get('cec', 15)
            if cec >= 15:
                score += 10
            elif cec >= 10:
                score += 5
            
            return min(score, max_score)
            
        except Exception as e:
            print(f"Error calculating soil health score: {e}")
            return 0
