import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import json
import os

class AnalyticsDashboard:
    def __init__(self):
        self.performance_cache = {}
        self.analytics_data = {}
        self.load_analytics_data()
    
    def load_analytics_data(self):
        """Load analytics data from storage"""
        try:
            if os.path.exists('analytics_data.json'):
                with open('analytics_data.json', 'r') as f:
                    self.analytics_data = json.load(f)
        except Exception as e:
            print(f"Error loading analytics data: {e}")
            self.analytics_data = {}
    
    def save_analytics_data(self):
        """Save analytics data to storage"""
        try:
            with open('analytics_data.json', 'w') as f:
                json.dump(self.analytics_data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving analytics data: {e}")
    
    def get_farm_performance(self):
        """Get comprehensive farm performance analytics"""
        try:
            # Generate realistic farm performance data
            # In production, this would aggregate data from various farm management systems
            
            # Field performance data
            fields = [
                {'field_name': 'Field A', 'crop_type': 'Wheat', 'area': 2.5, 'yield_per_hectare': 3.8},
                {'field_name': 'Field B', 'crop_type': 'Corn', 'area': 1.8, 'yield_per_hectare': 5.2},
                {'field_name': 'Field C', 'crop_type': 'Rice', 'area': 3.0, 'yield_per_hectare': 4.1},
                {'field_name': 'Field D', 'crop_type': 'Tomatoes', 'area': 2.0, 'yield_per_hectare': 42.0},
                {'field_name': 'Field E', 'crop_type': 'Soybeans', 'area': 1.5, 'yield_per_hectare': 2.9}
            ]
            
            # Calculate total yield
            total_yield = sum(field['area'] * field['yield_per_hectare'] for field in fields)
            
            # Performance changes (compared to previous period)
            yield_change = np.random.uniform(-5, 15)  # -5% to +15% change
            efficiency_change = np.random.uniform(-2, 8)  # -2% to +8% change
            
            # Generate health metrics data
            dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
            health_metrics = []
            
            for date in dates:
                # Simulate seasonal patterns and realistic variations
                day_of_year = date.timetuple().tm_yday
                seasonal_factor = np.sin(2 * np.pi * day_of_year / 365)
                
                health_metrics.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'growth_rate': max(0, 75 + seasonal_factor * 15 + np.random.normal(0, 5)),
                    'pest_pressure': max(0, min(100, 30 - seasonal_factor * 10 + np.random.normal(0, 8))),
                    'disease_incidence': max(0, min(100, 20 + seasonal_factor * 5 + np.random.normal(0, 6))),
                    'nutrient_status': max(0, min(100, 80 + np.random.normal(0, 10)))
                })
            
            performance_data = {
                'total_yield': round(total_yield, 1),
                'yield_change': round(yield_change, 1),
                'efficiency': 87.5,
                'efficiency_change': round(efficiency_change, 1),
                'resource_utilization': 82.3,
                'cost_savings': 15420.50,
                'field_yields': fields,
                'health_metrics': health_metrics
            }
            
            # Cache the results
            self.performance_cache['last_updated'] = datetime.now().isoformat()
            self.performance_cache['data'] = performance_data
            
            return performance_data
            
        except Exception as e:
            print(f"Error getting farm performance: {e}")
            return None
    
    def get_resource_efficiency(self):
        """Get resource efficiency analytics"""
        try:
            # Generate resource efficiency data
            # In production, this would come from resource optimization systems
            
            # Calculate efficiency metrics
            water_usage_data = self._generate_water_usage_data()
            fertilizer_usage_data = self._generate_fertilizer_usage_data()
            labor_usage_data = self._generate_labor_usage_data()
            
            # Calculate efficiency scores
            water_efficiency = self._calculate_water_efficiency(water_usage_data)
            fertilizer_efficiency = self._calculate_fertilizer_efficiency(fertilizer_usage_data)
            labor_efficiency = self._calculate_labor_efficiency(labor_usage_data)
            
            # Generate usage trends
            dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
            usage_trends = []
            
            for i, date in enumerate(dates):
                # Add seasonal and weekly patterns
                weekly_pattern = np.sin(2 * np.pi * i / 7) * 0.2
                seasonal_trend = i / 30 * 0.1  # Slight increasing trend
                
                usage_trends.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'water_usage': max(0, 1000 + weekly_pattern * 200 + seasonal_trend * 500 + np.random.normal(0, 100)),
                    'fertilizer_usage': max(0, 50 + weekly_pattern * 10 + seasonal_trend * 20 + np.random.normal(0, 5)),
                    'labor_hours': max(0, 40 + weekly_pattern * 8 + seasonal_trend * 10 + np.random.normal(0, 3))
                })
            
            # Generate field efficiency matrix
            fields = ['Field A', 'Field B', 'Field C', 'Field D', 'Field E']
            resources = ['Water', 'Fertilizer', 'Labor', 'Energy']
            
            efficiency_matrix = []
            for field in fields:
                field_efficiency = []
                for resource in resources:
                    # Generate efficiency score (60-95%)
                    efficiency = np.random.uniform(60, 95)
                    field_efficiency.append(round(efficiency, 1))
                efficiency_matrix.append(field_efficiency)
            
            # Create DataFrame for heatmap
            efficiency_df = pd.DataFrame(efficiency_matrix, index=fields, columns=resources)
            
            return {
                'water_efficiency': water_efficiency,
                'fertilizer_efficiency': fertilizer_efficiency,
                'labor_efficiency': labor_efficiency,
                'total_water_used': sum(trend['water_usage'] for trend in usage_trends),
                'total_fertilizer_used': sum(trend['fertilizer_usage'] for trend in usage_trends),
                'total_labor_hours': sum(trend['labor_hours'] for trend in usage_trends),
                'usage_trends': usage_trends,
                'field_efficiency': efficiency_df.to_dict('split')
            }
            
        except Exception as e:
            print(f"Error getting resource efficiency: {e}")
            return None
    
    def _generate_water_usage_data(self):
        """Generate water usage data for analysis"""
        return {
            'irrigation_water': 25000,  # liters
            'crop_water_used': 23000,   # liters
            'efficiency_target': 90,    # percentage
            'actual_efficiency': 88.5   # percentage
        }
    
    def _generate_fertilizer_usage_data(self):
        """Generate fertilizer usage data for analysis"""
        return {
            'nitrogen_applied': 180,    # kg
            'phosphorus_applied': 90,   # kg
            'potassium_applied': 120,   # kg
            'uptake_efficiency': 75,    # percentage
            'soil_test_optimal': True
        }
    
    def _generate_labor_usage_data(self):
        """Generate labor usage data for analysis"""
        return {
            'total_hours': 320,
            'productive_hours': 285,
            'efficiency_target': 90,
            'actual_efficiency': 89.1
        }
    
    def _calculate_water_efficiency(self, water_data):
        """Calculate water use efficiency"""
        target_efficiency = water_data.get('efficiency_target', 90)
        actual_efficiency = water_data.get('actual_efficiency', 85)
        
        # Calculate efficiency score relative to target
        efficiency_score = (actual_efficiency / target_efficiency) * 100
        return min(100, round(efficiency_score, 1))
    
    def _calculate_fertilizer_efficiency(self, fertilizer_data):
        """Calculate fertilizer use efficiency"""
        uptake_efficiency = fertilizer_data.get('uptake_efficiency', 75)
        soil_optimal = fertilizer_data.get('soil_test_optimal', False)
        
        # Adjust efficiency based on soil conditions
        if soil_optimal:
            efficiency_score = min(100, uptake_efficiency * 1.1)
        else:
            efficiency_score = uptake_efficiency * 0.9
        
        return round(efficiency_score, 1)
    
    def _calculate_labor_efficiency(self, labor_data):
        """Calculate labor efficiency"""
        total_hours = labor_data.get('total_hours', 320)
        productive_hours = labor_data.get('productive_hours', 285)
        
        if total_hours > 0:
            efficiency = (productive_hours / total_hours) * 100
        else:
            efficiency = 0
        
        return round(efficiency, 1)
    
    def get_roi_analysis(self):
        """Get return on investment analysis"""
        try:
            # Generate ROI data
            # In production, this would integrate with financial management systems
            
            # Overall farm financials
            total_revenue = 125000
            total_costs = 95000
            net_profit = total_revenue - total_costs
            overall_roi = (net_profit / total_costs) * 100
            roi_change = np.random.uniform(-3, 12)  # -3% to +12% change
            
            # ROI by crop type
            crop_roi_data = [
                {'crop_type': 'Wheat', 'revenue': 25000, 'costs': 18000, 'roi_percentage': 38.9},
                {'crop_type': 'Corn', 'revenue': 28000, 'costs': 20000, 'roi_percentage': 40.0},
                {'crop_type': 'Rice', 'revenue': 35000, 'costs': 28000, 'roi_percentage': 25.0},
                {'crop_type': 'Tomatoes', 'revenue': 45000, 'costs': 25000, 'roi_percentage': 80.0},
                {'crop_type': 'Soybeans', 'revenue': 18000, 'costs': 12000, 'roi_percentage': 50.0}
            ]
            
            # Cost breakdown
            cost_breakdown = [
                {'category': 'Seeds/Planting', 'amount': 15000},
                {'category': 'Fertilizers', 'amount': 20000},
                {'category': 'Pest Control', 'amount': 12000},
                {'category': 'Labor', 'amount': 25000},
                {'category': 'Equipment/Fuel', 'amount': 13000},
                {'category': 'Water/Irrigation', 'amount': 8000},
                {'category': 'Other', 'amount': 2000}
            ]
            
            # Revenue streams
            revenue_streams = [
                {'category': 'Crop Sales', 'subcategory': 'Grains', 'amount': 53000},
                {'category': 'Crop Sales', 'subcategory': 'Vegetables', 'amount': 45000},
                {'category': 'Crop Sales', 'subcategory': 'Premium Products', 'amount': 20000},
                {'category': 'Government Subsidies', 'subcategory': 'Conservation', 'amount': 5000},
                {'category': 'Other Income', 'subcategory': 'Equipment Rental', 'amount': 2000}
            ]
            
            # Investment recommendations
            investment_recommendations = [
                {
                    'investment_type': 'Precision Irrigation System',
                    'initial_cost': 25000,
                    'expected_roi': 35.0,
                    'payback_period': 36,
                    'risk_level': 'Low',
                    'priority': 'High',
                    'confidence': 85,
                    'description': 'Automated drip irrigation system with soil moisture sensors to optimize water usage and improve crop yields.'
                },
                {
                    'investment_type': 'Soil Testing Equipment',
                    'initial_cost': 8000,
                    'expected_roi': 42.0,
                    'payback_period': 24,
                    'risk_level': 'Low',
                    'priority': 'Medium',
                    'confidence': 90,
                    'description': 'Portable soil analysis equipment for real-time nutrient monitoring and precision fertilizer application.'
                },
                {
                    'investment_type': 'Weather Monitoring Station',
                    'initial_cost': 5000,
                    'expected_roi': 28.0,
                    'payback_period': 30,
                    'risk_level': 'Low',
                    'priority': 'Medium',
                    'confidence': 80,
                    'description': 'Advanced weather station with disease prediction models to optimize spraying schedules.'
                },
                {
                    'investment_type': 'Greenhouse Expansion',
                    'initial_cost': 75000,
                    'expected_roi': 22.0,
                    'payback_period': 48,
                    'risk_level': 'Medium',
                    'priority': 'Low',
                    'confidence': 70,
                    'description': 'Climate-controlled greenhouse for high-value crop production and season extension.'
                }
            ]
            
            return {
                'overall_roi': round(overall_roi, 1),
                'roi_change': round(roi_change, 1),
                'total_revenue': total_revenue,
                'total_costs': total_costs,
                'net_profit': net_profit,
                'crop_roi': crop_roi_data,
                'cost_breakdown': cost_breakdown,
                'revenue_streams': revenue_streams,
                'investment_recommendations': investment_recommendations
            }
            
        except Exception as e:
            print(f"Error getting ROI analysis: {e}")
            return None
    
    def generate_performance_report(self, report_type='monthly'):
        """Generate comprehensive performance report"""
        try:
            report_data = {
                'report_type': report_type,
                'generated_date': datetime.now().isoformat(),
                'farm_performance': self.get_farm_performance(),
                'resource_efficiency': self.get_resource_efficiency(),
                'roi_analysis': self.get_roi_analysis()
            }
            
            # Calculate summary metrics
            summary = self._calculate_summary_metrics(report_data)
            report_data['summary'] = summary
            
            # Generate recommendations
            recommendations = self._generate_performance_recommendations(report_data)
            report_data['recommendations'] = recommendations
            
            return report_data
            
        except Exception as e:
            print(f"Error generating performance report: {e}")
            return None
    
    def _calculate_summary_metrics(self, report_data):
        """Calculate summary metrics from report data"""
        try:
            farm_perf = report_data.get('farm_performance', {})
            resource_eff = report_data.get('resource_efficiency', {})
            roi_data = report_data.get('roi_analysis', {})
            
            return {
                'overall_score': round((farm_perf.get('efficiency', 0) + 
                                     resource_eff.get('water_efficiency', 0) + 
                                     roi_data.get('overall_roi', 0)) / 3, 1),
                'top_performing_field': max(farm_perf.get('field_yields', []), 
                                          key=lambda x: x.get('yield_per_hectare', 0), 
                                          default={}).get('field_name', 'Unknown'),
                'primary_concern': self._identify_primary_concern(report_data),
                'improvement_potential': round(np.random.uniform(15, 35), 1)  # Percentage
            }
            
        except Exception as e:
            print(f"Error calculating summary metrics: {e}")
            return {}
    
    def _identify_primary_concern(self, report_data):
        """Identify primary area of concern"""
        try:
            resource_eff = report_data.get('resource_efficiency', {})
            
            efficiencies = {
                'Water Usage': resource_eff.get('water_efficiency', 100),
                'Fertilizer Usage': resource_eff.get('fertilizer_efficiency', 100),
                'Labor Management': resource_eff.get('labor_efficiency', 100)
            }
            
            # Find the area with lowest efficiency
            primary_concern = min(efficiencies.items(), key=lambda x: x[1])
            
            if primary_concern[1] < 70:
                return f"Low {primary_concern[0]} efficiency ({primary_concern[1]:.1f}%)"
            else:
                return "All systems operating efficiently"
                
        except Exception as e:
            return "Unable to identify primary concern"
    
    def _generate_performance_recommendations(self, report_data):
        """Generate performance improvement recommendations"""
        try:
            recommendations = []
            
            # Analyze performance data and generate recommendations
            farm_perf = report_data.get('farm_performance', {})
            resource_eff = report_data.get('resource_efficiency', {})
            roi_data = report_data.get('roi_analysis', {})
            
            # Efficiency-based recommendations
            if resource_eff.get('water_efficiency', 100) < 80:
                recommendations.append({
                    'category': 'Water Management',
                    'priority': 'High',
                    'recommendation': 'Implement precision irrigation with soil moisture sensors',
                    'expected_impact': '15-20% water savings',
                    'timeline': '2-3 months'
                })
            
            if resource_eff.get('fertilizer_efficiency', 100) < 75:
                recommendations.append({
                    'category': 'Nutrient Management',
                    'priority': 'Medium',
                    'recommendation': 'Conduct detailed soil testing and implement variable-rate fertilization',
                    'expected_impact': '10-15% cost reduction',
                    'timeline': '1-2 months'
                })
            
            # ROI-based recommendations
            if roi_data.get('overall_roi', 0) < 25:
                recommendations.append({
                    'category': 'Financial Performance',
                    'priority': 'High',
                    'recommendation': 'Focus on high-value crops and reduce input costs',
                    'expected_impact': '20-25% profit increase',
                    'timeline': '6-12 months'
                })
            
            # Yield-based recommendations
            field_yields = farm_perf.get('field_yields', [])
            if field_yields:
                avg_yield = np.mean([field.get('yield_per_hectare', 0) for field in field_yields])
                low_yield_fields = [field for field in field_yields 
                                  if field.get('yield_per_hectare', 0) < avg_yield * 0.8]
                
                if low_yield_fields:
                    recommendations.append({
                        'category': 'Yield Optimization',
                        'priority': 'Medium',
                        'recommendation': f"Investigate soil and management issues in {', '.join([f['field_name'] for f in low_yield_fields])}",
                        'expected_impact': '10-15% yield increase',
                        'timeline': '3-6 months'
                    })
            
            return recommendations
            
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return []
    
    def create_dashboard_charts(self, chart_type, data):
        """Create interactive charts for dashboard"""
        try:
            if chart_type == 'yield_comparison':
                return self._create_yield_comparison_chart(data)
            elif chart_type == 'resource_efficiency':
                return self._create_resource_efficiency_chart(data)
            elif chart_type == 'cost_breakdown':
                return self._create_cost_breakdown_chart(data)
            elif chart_type == 'roi_trends':
                return self._create_roi_trends_chart(data)
            else:
                return None
                
        except Exception as e:
            print(f"Error creating dashboard charts: {e}")
            return None
    
    def _create_yield_comparison_chart(self, data):
        """Create yield comparison chart"""
        try:
            fields = data.get('field_yields', [])
            if not fields:
                return None
            
            fig = px.bar(fields, x='field_name', y='yield_per_hectare', 
                        color='crop_type', title='Yield Performance by Field')
            fig.update_layout(xaxis_title='Field', yaxis_title='Yield (tons/ha)')
            
            return fig
            
        except Exception as e:
            print(f"Error creating yield comparison chart: {e}")
            return None
    
    def _create_resource_efficiency_chart(self, data):
        """Create resource efficiency radar chart"""
        try:
            categories = ['Water Efficiency', 'Fertilizer Efficiency', 'Labor Efficiency']
            values = [
                data.get('water_efficiency', 0),
                data.get('fertilizer_efficiency', 0),
                data.get('labor_efficiency', 0)
            ]
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='Current Efficiency'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )
                ),
                title='Resource Efficiency Overview'
            )
            
            return fig
            
        except Exception as e:
            print(f"Error creating resource efficiency chart: {e}")
            return None
    
    def _create_cost_breakdown_chart(self, data):
        """Create cost breakdown pie chart"""
        try:
            cost_data = data.get('cost_breakdown', [])
            if not cost_data:
                return None
            
            fig = px.pie(cost_data, values='amount', names='category',
                        title='Farm Operating Costs Breakdown')
            
            return fig
            
        except Exception as e:
            print(f"Error creating cost breakdown chart: {e}")
            return None
    
    def _create_roi_trends_chart(self, data):
        """Create ROI trends chart"""
        try:
            crop_roi = data.get('crop_roi', [])
            if not crop_roi:
                return None
            
            fig = px.bar(crop_roi, x='crop_type', y='roi_percentage',
                        title='Return on Investment by Crop Type')
            fig.update_layout(xaxis_title='Crop Type', yaxis_title='ROI (%)')
            
            return fig
            
        except Exception as e:
            print(f"Error creating ROI trends chart: {e}")
            return None

