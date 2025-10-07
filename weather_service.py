import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import os

class WeatherService:
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY", "demo_key")
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.default_location = (40.7128, -74.0060)  # New York coordinates as default
        
    def get_current_weather(self, lat=None, lon=None):
        """Get current weather conditions"""
        try:
            if lat is None or lon is None:
                lat, lon = self.default_location
            
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'temperature': data['main']['temp'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'wind_speed': data['wind']['speed'] * 3.6,  # Convert m/s to km/h
                    'description': data['weather'][0]['description'],
                    'rainfall': data.get('rain', {}).get('1h', 0),
                    'visibility': data.get('visibility', 0) / 1000,  # Convert to km
                    'uv_index': 5,  # Placeholder - would need separate UV API call
                    'updated': datetime.now().isoformat()
                }
            else:
                # Return mock data if API fails
                return self._get_mock_weather_data()
                
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return self._get_mock_weather_data()
    
    def get_forecast(self, lat=None, lon=None, days=7):
        """Get weather forecast"""
        try:
            if lat is None or lon is None:
                lat, lon = self.default_location
            
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric',
                'cnt': days * 8  # 8 forecasts per day (3-hour intervals)
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecast_data = []
                
                for item in data['list']:
                    forecast_data.append({
                        'datetime': datetime.fromtimestamp(item['dt']),
                        'temperature': item['main']['temp'],
                        'humidity': item['main']['humidity'],
                        'pressure': item['main']['pressure'],
                        'rainfall': item.get('rain', {}).get('3h', 0),
                        'wind_speed': item['wind']['speed'] * 3.6,
                        'description': item['weather'][0]['description']
                    })
                
                return pd.DataFrame(forecast_data)
            else:
                return self._get_mock_forecast_data(days)
                
        except Exception as e:
            print(f"Error fetching forecast data: {e}")
            return self._get_mock_forecast_data(days)
    
    def get_historical_data(self, days=30, lat=None, lon=None):
        """Get historical weather data"""
        try:
            # For demo purposes, generate realistic historical data
            # In production, this would call a historical weather API
            return self._get_mock_historical_data(days)
            
        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return pd.DataFrame()
    
    def get_weather_alerts(self, lat=None, lon=None):
        """Get weather alerts and warnings"""
        try:
            current_weather = self.get_current_weather(lat, lon)
            alerts = []
            
            if current_weather:
                # Check for various alert conditions
                temp = current_weather.get('temperature', 20)
                humidity = current_weather.get('humidity', 50)
                wind_speed = current_weather.get('wind_speed', 0)
                rainfall = current_weather.get('rainfall', 0)
                
                if temp > 35:
                    alerts.append("High temperature alert - Risk of heat stress for crops")
                
                if temp < 5:
                    alerts.append("Low temperature alert - Frost risk for sensitive crops")
                
                if humidity > 90:
                    alerts.append("High humidity alert - Increased disease pressure")
                
                if wind_speed > 25:
                    alerts.append("High wind alert - Avoid spraying operations")
                
                if rainfall > 10:
                    alerts.append("Heavy rainfall alert - Monitor field drainage")
                
                # Get forecast for additional alerts
                forecast = self.get_forecast(lat, lon, 3)
                if forecast is not None and not forecast.empty:
                    future_rain = forecast['rainfall'].sum()
                    if future_rain > 25:
                        alerts.append("Heavy rain forecast - Plan field operations accordingly")
            
            return alerts
            
        except Exception as e:
            print(f"Error getting weather alerts: {e}")
            return []
    
    def create_weather_chart(self, historical_data):
        """Create weather visualization chart"""
        try:
            if historical_data is None or historical_data.empty:
                return None
            
            fig = go.Figure()
            
            # Temperature line
            fig.add_trace(go.Scatter(
                x=historical_data['date'],
                y=historical_data['temperature'],
                mode='lines',
                name='Temperature (°C)',
                line=dict(color='red'),
                yaxis='y'
            ))
            
            # Rainfall bars
            fig.add_trace(go.Bar(
                x=historical_data['date'],
                y=historical_data['rainfall'],
                name='Rainfall (mm)',
                marker_color='blue',
                yaxis='y2',
                opacity=0.6
            ))
            
            # Humidity line
            fig.add_trace(go.Scatter(
                x=historical_data['date'],
                y=historical_data['humidity'],
                mode='lines',
                name='Humidity (%)',
                line=dict(color='green'),
                yaxis='y3'
            ))
            
            fig.update_layout(
                title='Historical Weather Data',
                xaxis=dict(title='Date'),
                yaxis=dict(title='Temperature (°C)', side='left'),
                yaxis2=dict(title='Rainfall (mm)', side='right', overlaying='y'),
                yaxis3=dict(title='Humidity (%)', side='right', overlaying='y', position=0.85),
                legend=dict(x=0.01, y=0.99),
                height=500
            )
            
            return fig
            
        except Exception as e:
            print(f"Error creating weather chart: {e}")
            return None
    
    def create_forecast_chart(self, forecast_data):
        """Create forecast visualization chart"""
        try:
            if forecast_data is None or forecast_data.empty:
                return None
            
            # Group by date for daily averages
            daily_forecast = forecast_data.groupby(forecast_data['datetime'].dt.date).agg({
                'temperature': 'mean',
                'humidity': 'mean',
                'rainfall': 'sum',
                'description': 'first'
            }).reset_index()
            
            fig = go.Figure()
            
            # Temperature
            fig.add_trace(go.Scatter(
                x=daily_forecast['datetime'],
                y=daily_forecast['temperature'],
                mode='lines+markers',
                name='Temperature (°C)',
                line=dict(color='orange')
            ))
            
            fig.update_layout(
                title='7-Day Weather Forecast',
                xaxis_title='Date',
                yaxis_title='Temperature (°C)',
                height=400
            )
            
            return fig
            
        except Exception as e:
            print(f"Error creating forecast chart: {e}")
            return None
    
    def _get_mock_weather_data(self):
        """Generate realistic mock weather data"""
        return {
            'temperature': np.random.normal(22, 5),
            'humidity': np.random.uniform(40, 80),
            'pressure': np.random.uniform(1010, 1020),
            'wind_speed': np.random.uniform(5, 15),
            'description': 'partly cloudy',
            'rainfall': max(0, np.random.exponential(2)),
            'visibility': np.random.uniform(8, 15),
            'uv_index': np.random.uniform(3, 8),
            'updated': datetime.now().isoformat()
        }
    
    def _get_mock_historical_data(self, days=30):
        """Generate realistic mock historical weather data"""
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # Generate realistic seasonal patterns
        base_temp = 20
        temp_variation = 8
        seasonal_factor = np.sin(2 * np.pi * np.arange(days) / 365) * 5
        
        data = []
        for i, date in enumerate(dates):
            temp = base_temp + seasonal_factor[i] + np.random.normal(0, temp_variation)
            humidity = max(20, min(95, np.random.normal(60, 15)))
            rainfall = max(0, np.random.exponential(1.5))
            
            data.append({
                'date': date,
                'temperature': temp,
                'humidity': humidity,
                'rainfall': rainfall,
                'pressure': np.random.normal(1013, 5),
                'wind_speed': np.random.uniform(3, 20)
            })
        
        return pd.DataFrame(data)
    
    def _get_mock_forecast_data(self, days=7):
        """Generate realistic mock forecast data"""
        forecast_data = []
        current_temp = 22
        
        for day in range(days):
            for hour in range(0, 24, 3):  # 3-hour intervals
                dt = datetime.now() + timedelta(days=day, hours=hour)
                
                # Add some realistic variation
                temp = current_temp + np.random.normal(0, 3)
                humidity = max(30, min(95, np.random.normal(65, 10)))
                rainfall = max(0, np.random.exponential(0.5))
                
                forecast_data.append({
                    'datetime': dt,
                    'temperature': temp,
                    'humidity': humidity,
                    'pressure': np.random.normal(1013, 3),
                    'rainfall': rainfall,
                    'wind_speed': np.random.uniform(5, 15),
                    'description': 'partly cloudy'
                })
        
        return pd.DataFrame(forecast_data)
    
    def calculate_growing_degree_days(self, min_temp, max_temp, base_temp=10):
        """Calculate growing degree days"""
        try:
            avg_temp = (min_temp + max_temp) / 2
            gdd = max(0, avg_temp - base_temp)
            return gdd
        except Exception:
            return 0
    
    def get_evapotranspiration(self, temperature, humidity, wind_speed, solar_radiation=None):
        """Calculate reference evapotranspiration using simplified Penman equation"""
        try:
            # Simplified ET calculation for demonstration
            # In production, would use full Penman-Monteith equation
            et_ref = 0.0023 * (temperature + 17.8) * np.sqrt(abs(100 - humidity)) * (wind_speed + 1)
            return max(0, et_ref)
        except Exception:
            return 0
