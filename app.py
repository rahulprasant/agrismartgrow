import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import custom modules
from field_management import FieldManager
from weather_service import WeatherService
from soil_service import SoilService
from resource_optimizer import ResourceOptimizer
from task_scheduler import TaskScheduler
from ai_advisor import AIAdvisor
from yield_predictor import YieldPredictor
from irrigation_system import IrrigationSystem
from pest_management import PestManager
from analytics_dashboard import AnalyticsDashboard
from data_models import Field, Crop, Task

# Configure page
st.set_page_config(
    page_title="Smart Agricultural Management System",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize services
@st.cache_resource
def initialize_services():
    field_manager = FieldManager()
    weather_service = WeatherService()
    soil_service = SoilService()
    resource_optimizer = ResourceOptimizer()
    task_scheduler = TaskScheduler()
    ai_advisor = AIAdvisor()
    yield_predictor = YieldPredictor()
    irrigation_system = IrrigationSystem()
    pest_manager = PestManager()
    analytics_dashboard = AnalyticsDashboard()
    
    return {
        'field_manager': field_manager,
        'weather_service': weather_service,
        'soil_service': soil_service,
        'resource_optimizer': resource_optimizer,
        'task_scheduler': task_scheduler,
        'ai_advisor': ai_advisor,
        'yield_predictor': yield_predictor,
        'irrigation_system': irrigation_system,
        'pest_manager': pest_manager,
        'analytics_dashboard': analytics_dashboard
    }

def main():
    st.title("🌱 Smart Agricultural Management System")
    st.markdown("---")
    
    # Initialize services
    services = initialize_services()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Select Module",
        [
            "Dashboard Overview",
            "Field Management",
            "Weather Monitoring",
            "Soil Analysis",
            "Resource Optimization",
            "Task Scheduling",
            "AI Crop Advisor",
            "Yield Prediction",
            "Irrigation Management",
            "Pest Management",
            "Analytics & Reports"
        ]
    )
    
    # Main content area
    if page == "Dashboard Overview":
        dashboard_overview(services)
    elif page == "Field Management":
        field_management_page(services)
    elif page == "Weather Monitoring":
        weather_monitoring_page(services)
    elif page == "Soil Analysis":
        soil_analysis_page(services)
    elif page == "Resource Optimization":
        resource_optimization_page(services)
    elif page == "Task Scheduling":
        task_scheduling_page(services)
    elif page == "AI Crop Advisor":
        ai_advisor_page(services)
    elif page == "Yield Prediction":
        yield_prediction_page(services)
    elif page == "Irrigation Management":
        irrigation_management_page(services)
    elif page == "Pest Management":
        pest_management_page(services)
    elif page == "Analytics & Reports":
        analytics_reports_page(services)

def dashboard_overview(services):
    st.header("Farm Dashboard Overview")
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Active Fields", "12", "+2")
    
    with col2:
        st.metric("Irrigation Zones", "24", "+3")
    
    with col3:
        st.metric("Pending Tasks", "8", "-5")
    
    with col4:
        st.metric("Weather Alert", "Normal", "0")
    
    st.markdown("---")
    
    # Main dashboard content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Field Network Overview")
        try:
            field_graph = services['field_manager'].create_field_network_graph()
            if field_graph:
                st.plotly_chart(field_graph, use_container_width=True)
            else:
                st.info("No field data available. Please add fields in the Field Management section.")
        except Exception as e:
            st.error(f"Error loading field network: {str(e)}")
    
    with col2:
        st.subheader("Today's Tasks")
        try:
            today_tasks = services['task_scheduler'].get_today_tasks()
            if today_tasks:
                for task in today_tasks[:5]:  # Show top 5 tasks
                    st.write(f"• {task['task']} - {task['priority']}")
            else:
                st.info("No tasks scheduled for today.")
        except Exception as e:
            st.error(f"Error loading tasks: {str(e)}")
    
    # Weather and soil overview
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Weather Overview")
        try:
            weather_data = services['weather_service'].get_current_weather()
            if weather_data:
                st.metric("Temperature", f"{weather_data.get('temperature', 'N/A')}°C")
                st.metric("Humidity", f"{weather_data.get('humidity', 'N/A')}%")
                st.metric("Rainfall", f"{weather_data.get('rainfall', 'N/A')}mm")
            else:
                st.info("Weather data unavailable")
        except Exception as e:
            st.error(f"Error loading weather data: {str(e)}")
    
    with col2:
        st.subheader("Soil Conditions")
        try:
            soil_data = services['soil_service'].get_average_soil_conditions()
            if soil_data:
                st.metric("Average pH", f"{soil_data.get('ph', 'N/A')}")
                st.metric("Moisture", f"{soil_data.get('moisture', 'N/A')}%")
                st.metric("NPK Level", f"{soil_data.get('npk', 'N/A')}")
            else:
                st.info("Soil data unavailable")
        except Exception as e:
            st.error(f"Error loading soil data: {str(e)}")

def field_management_page(services):
    st.header("Field Management System")
    
    tab1, tab2, tab3 = st.tabs(["Field Overview", "Add/Edit Fields", "Network Analysis"])
    
    with tab1:
        st.subheader("Field Network Visualization")
        try:
            network_graph = services['field_manager'].create_field_network_graph()
            if network_graph:
                st.plotly_chart(network_graph, use_container_width=True)
            else:
                st.info("No fields configured. Please add fields using the 'Add/Edit Fields' tab.")
        except Exception as e:
            st.error(f"Error creating field network: {str(e)}")
        
        # Field list
        st.subheader("Field Summary")
        try:
            fields = services['field_manager'].get_all_fields()
            if fields:
                df = pd.DataFrame(fields)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No fields available.")
        except Exception as e:
            st.error(f"Error loading fields: {str(e)}")
    
    with tab2:
        st.subheader("Add New Field")
        
        col1, col2 = st.columns(2)
        
        with col1:
            field_name = st.text_input("Field Name")
            crop_type = st.selectbox("Crop Type", 
                ["Wheat", "Corn", "Rice", "Soybeans", "Tomatoes", "Potatoes", "Cotton"])
            area = st.number_input("Area (hectares)", min_value=0.1, value=1.0)
            location = st.text_input("Location (lat, lon)", placeholder="40.7128, -74.0060")
        
        with col2:
            irrigation_type = st.selectbox("Irrigation Type", 
                ["Drip", "Sprinkler", "Flood", "Manual"])
            soil_type = st.selectbox("Soil Type", 
                ["Clay", "Sandy", "Loam", "Silt", "Rocky"])
            planting_date = st.date_input("Planting Date")
            expected_harvest = st.date_input("Expected Harvest Date")
        
        if st.button("Add Field"):
            if field_name and location:
                try:
                    lat, lon = map(float, location.split(','))
                    field_data = {
                        'name': field_name,
                        'crop_type': crop_type,
                        'area': area,
                        'latitude': lat,
                        'longitude': lon,
                        'irrigation_type': irrigation_type,
                        'soil_type': soil_type,
                        'planting_date': planting_date.isoformat(),
                        'expected_harvest': expected_harvest.isoformat()
                    }
                    services['field_manager'].add_field(field_data)
                    st.success(f"Field '{field_name}' added successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error adding field: {str(e)}")
            else:
                st.warning("Please fill in all required fields.")
    
    with tab3:
        st.subheader("Network Analysis")
        try:
            analysis = services['field_manager'].analyze_field_network()
            if analysis:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Total Fields", analysis.get('total_fields', 0))
                    st.metric("Connected Components", analysis.get('components', 0))
                
                with col2:
                    st.metric("Average Connections", f"{analysis.get('avg_connections', 0):.1f}")
                    st.metric("Network Density", f"{analysis.get('density', 0):.2f}")
                
                if 'recommendations' in analysis:
                    st.subheader("Optimization Recommendations")
                    for rec in analysis['recommendations']:
                        st.write(f"• {rec}")
            else:
                st.info("No network analysis available.")
        except Exception as e:
            st.error(f"Error in network analysis: {str(e)}")

def weather_monitoring_page(services):
    st.header("Weather Monitoring System")
    
    # Current weather
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Current Weather Conditions")
        try:
            weather = services['weather_service'].get_current_weather()
            if weather:
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("Temperature", f"{weather.get('temperature', 'N/A')}°C")
                with c2:
                    st.metric("Humidity", f"{weather.get('humidity', 'N/A')}%")
                with c3:
                    st.metric("Wind Speed", f"{weather.get('wind_speed', 'N/A')} km/h")
                with c4:
                    st.metric("Pressure", f"{weather.get('pressure', 'N/A')} hPa")
            else:
                st.info("Weather data unavailable. Please check your API configuration.")
        except Exception as e:
            st.error(f"Error loading weather data: {str(e)}")
    
    with col2:
        st.subheader("Weather Alerts")
        try:
            alerts = services['weather_service'].get_weather_alerts()
            if alerts:
                for alert in alerts:
                    st.warning(f"⚠️ {alert}")
            else:
                st.success("No weather alerts")
        except Exception as e:
            st.error(f"Error loading alerts: {str(e)}")
    
    # Historical and forecast data
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Historical Data", "Forecast"])
    
    with tab1:
        st.subheader("Historical Weather Data")
        try:
            historical_data = services['weather_service'].get_historical_data(days=30)
            if historical_data and not historical_data.empty:
                fig = services['weather_service'].create_weather_chart(historical_data)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No historical data available.")
        except Exception as e:
            st.error(f"Error loading historical data: {str(e)}")
    
    with tab2:
        st.subheader("7-Day Weather Forecast")
        try:
            forecast = services['weather_service'].get_forecast()
            if forecast:
                forecast_fig = services['weather_service'].create_forecast_chart(forecast)
                st.plotly_chart(forecast_fig, use_container_width=True)
            else:
                st.info("Forecast data unavailable.")
        except Exception as e:
            st.error(f"Error loading forecast: {str(e)}")

def soil_analysis_page(services):
    st.header("Soil Analysis System")
    
    # Soil condition input
    st.subheader("Get Soil Data")
    col1, col2 = st.columns(2)
    
    with col1:
        lat = st.number_input("Latitude", value=40.7128, format="%.4f")
        lon = st.number_input("Longitude", value=-74.0060, format="%.4f")
    
    with col2:
        depth_min = st.selectbox("Depth From (cm)", [0, 5, 15, 30, 60, 100])
        depth_max = st.selectbox("Depth To (cm)", [5, 15, 30, 60, 100, 200])
    
    if st.button("Get Soil Data"):
        try:
            soil_data = services['soil_service'].get_soil_data(lat, lon, depth_min, depth_max)
            if soil_data:
                st.success("Soil data retrieved successfully!")
                
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("pH Level", f"{soil_data.get('ph', 'N/A'):.1f}")
                
                with col2:
                    st.metric("Organic Matter", f"{soil_data.get('organic_matter', 'N/A'):.1f}%")
                
                with col3:
                    st.metric("Moisture", f"{soil_data.get('moisture', 'N/A'):.1f}%")
                
                with col4:
                    st.metric("Temperature", f"{soil_data.get('temperature', 'N/A'):.1f}°C")
                
                # NPK levels
                st.subheader("Nutrient Levels (NPK)")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Nitrogen (N)", f"{soil_data.get('nitrogen', 'N/A')} ppm")
                
                with col2:
                    st.metric("Phosphorus (P)", f"{soil_data.get('phosphorus', 'N/A')} ppm")
                
                with col3:
                    st.metric("Potassium (K)", f"{soil_data.get('potassium', 'N/A')} ppm")
                
                # Soil analysis chart
                st.subheader("Soil Profile Analysis")
                soil_chart = services['soil_service'].create_soil_chart(soil_data)
                if soil_chart:
                    st.plotly_chart(soil_chart, use_container_width=True)
                
                # Recommendations
                st.subheader("Soil Recommendations")
                recommendations = services['soil_service'].get_soil_recommendations(soil_data)
                for rec in recommendations:
                    st.write(f"• {rec}")
            else:
                st.error("Failed to retrieve soil data. Please check coordinates and try again.")
        except Exception as e:
            st.error(f"Error retrieving soil data: {str(e)}")

def resource_optimization_page(services):
    st.header("Resource Optimization System")
    
    tab1, tab2, tab3 = st.tabs(["Water Optimization", "Fertilizer Distribution", "Labor Allocation"])
    
    with tab1:
        st.subheader("Water Allocation Optimization")
        
        # Input parameters
        col1, col2 = st.columns(2)
        
        with col1:
            total_water = st.number_input("Total Water Available (liters)", min_value=0, value=10000)
            water_cost = st.number_input("Water Cost per Liter ($)", min_value=0.0, value=0.01, format="%.3f")
        
        with col2:
            efficiency_target = st.slider("Efficiency Target (%)", 0, 100, 85)
            priority_crop = st.selectbox("Priority Crop", ["Wheat", "Corn", "Rice", "Soybeans"])
        
        if st.button("Optimize Water Allocation"):
            try:
                optimization_result = services['resource_optimizer'].optimize_water_allocation(
                    total_water, water_cost, efficiency_target, priority_crop
                )
                
                if optimization_result:
                    st.success("Water allocation optimized!")
                    
                    # Display results
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Total Cost", f"${optimization_result.get('total_cost', 0):.2f}")
                        st.metric("Water Used", f"{optimization_result.get('water_used', 0):.0f}L")
                    
                    with col2:
                        st.metric("Efficiency", f"{optimization_result.get('efficiency', 0):.1f}%")
                        st.metric("Savings", f"${optimization_result.get('savings', 0):.2f}")
                    
                    # Allocation chart
                    if 'allocations' in optimization_result:
                        allocation_df = pd.DataFrame(optimization_result['allocations'])
                        fig = px.pie(allocation_df, values='amount', names='field', 
                                   title="Water Allocation by Field")
                        st.plotly_chart(fig)
            except Exception as e:
                st.error(f"Error in water optimization: {str(e)}")
    
    with tab2:
        st.subheader("Fertilizer Distribution Optimization")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fertilizer_budget = st.number_input("Fertilizer Budget ($)", min_value=0, value=5000)
            npk_ratio = st.text_input("NPK Ratio", value="10-10-10", help="Format: N-P-K")
        
        with col2:
            application_method = st.selectbox("Application Method", 
                ["Broadcast", "Band", "Foliar", "Fertigation"])
            timing = st.selectbox("Application Timing", 
                ["Pre-plant", "At-plant", "Side-dress", "Post-harvest"])
        
        if st.button("Optimize Fertilizer Distribution"):
            try:
                fertilizer_result = services['resource_optimizer'].optimize_fertilizer_distribution(
                    fertilizer_budget, npk_ratio, application_method, timing
                )
                
                if fertilizer_result:
                    st.success("Fertilizer distribution optimized!")
                    
                    # Display optimization results
                    for field_name, allocation in fertilizer_result.get('allocations', {}).items():
                        with st.expander(f"Field: {field_name}"):
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Amount", f"{allocation.get('amount', 0):.1f} kg")
                            with col2:
                                st.metric("Cost", f"${allocation.get('cost', 0):.2f}")
                            with col3:
                                st.metric("ROI", f"{allocation.get('roi', 0):.1f}%")
            except Exception as e:
                st.error(f"Error in fertilizer optimization: {str(e)}")
    
    with tab3:
        st.subheader("Labor Allocation Optimization")
        
        col1, col2 = st.columns(2)
        
        with col1:
            total_workers = st.number_input("Available Workers", min_value=1, value=10)
            hours_per_day = st.number_input("Hours per Day", min_value=1, max_value=12, value=8)
        
        with col2:
            hourly_wage = st.number_input("Hourly Wage ($)", min_value=0.0, value=15.0)
            skill_levels = st.multiselect("Required Skill Levels", 
                ["Beginner", "Intermediate", "Advanced", "Specialist"])
        
        if st.button("Optimize Labor Allocation"):
            try:
                labor_result = services['resource_optimizer'].optimize_labor_allocation(
                    total_workers, hours_per_day, hourly_wage, skill_levels
                )
                
                if labor_result:
                    st.success("Labor allocation optimized!")
                    
                    # Display results in a table
                    if 'schedule' in labor_result:
                        schedule_df = pd.DataFrame(labor_result['schedule'])
                        st.dataframe(schedule_df, use_container_width=True)
                    
                    # Cost summary
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Cost", f"${labor_result.get('total_cost', 0):.2f}")
                    with col2:
                        st.metric("Efficiency", f"{labor_result.get('efficiency', 0):.1f}%")
                    with col3:
                        st.metric("Utilization", f"{labor_result.get('utilization', 0):.1f}%")
            except Exception as e:
                st.error(f"Error in labor optimization: {str(e)}")

def task_scheduling_page(services):
    st.header("Task Scheduling System")
    
    tab1, tab2, tab3 = st.tabs(["Current Tasks", "Add New Task", "Schedule Optimization"])
    
    with tab1:
        st.subheader("Priority Task Queue")
        
        try:
            current_tasks = services['task_scheduler'].get_current_tasks()
            if current_tasks:
                # Display tasks in priority order
                for i, task in enumerate(current_tasks):
                    with st.expander(f"Priority {i+1}: {task.get('task_name', 'Unknown Task')}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write(f"**Field:** {task.get('field', 'N/A')}")
                            st.write(f"**Type:** {task.get('task_type', 'N/A')}")
                        
                        with col2:
                            st.write(f"**Due Date:** {task.get('due_date', 'N/A')}")
                            st.write(f"**Estimated Hours:** {task.get('hours', 'N/A')}")
                        
                        with col3:
                            st.write(f"**Priority:** {task.get('priority', 'N/A')}")
                            st.write(f"**Status:** {task.get('status', 'N/A')}")
                        
                        if st.button(f"Mark Complete", key=f"complete_{i}"):
                            services['task_scheduler'].complete_task(task.get('task_id'))
                            st.success("Task marked as complete!")
                            st.rerun()
            else:
                st.info("No tasks currently in the queue.")
        except Exception as e:
            st.error(f"Error loading tasks: {str(e)}")
    
    with tab2:
        st.subheader("Add New Task")
        
        col1, col2 = st.columns(2)
        
        with col1:
            task_name = st.text_input("Task Name")
            task_type = st.selectbox("Task Type", 
                ["Planting", "Irrigation", "Fertilizing", "Harvesting", "Pest Control", 
                 "Soil Testing", "Equipment Maintenance", "Weeding"])
            field = st.selectbox("Field", ["Field A", "Field B", "Field C", "Field D"])
            
        with col2:
            priority = st.selectbox("Priority Level", 
                ["Critical", "High", "Medium", "Low"])
            due_date = st.date_input("Due Date")
            estimated_hours = st.number_input("Estimated Hours", min_value=0.5, value=2.0)
        
        description = st.text_area("Task Description")
        
        if st.button("Add Task"):
            if task_name:
                try:
                    task_data = {
                        'task_name': task_name,
                        'task_type': task_type,
                        'field': field,
                        'priority': priority,
                        'due_date': due_date.isoformat(),
                        'hours': estimated_hours,
                        'description': description
                    }
                    
                    task_id = services['task_scheduler'].add_task(task_data)
                    st.success(f"Task '{task_name}' added successfully! Task ID: {task_id}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error adding task: {str(e)}")
            else:
                st.warning("Please enter a task name.")
    
    with tab3:
        st.subheader("Schedule Optimization")
        
        col1, col2 = st.columns(2)
        
        with col1:
            optimization_period = st.selectbox("Optimization Period", 
                ["Today", "This Week", "This Month", "Custom"])
            
            if optimization_period == "Custom":
                start_date = st.date_input("Start Date")
                end_date = st.date_input("End Date")
        
        with col2:
            resource_constraints = st.multiselect("Resource Constraints", 
                ["Labor Hours", "Equipment Availability", "Weather Windows", "Budget Limits"])
            
            optimization_goal = st.selectbox("Optimization Goal", 
                ["Minimize Time", "Minimize Cost", "Maximize Efficiency", "Balance All"])
        
        if st.button("Optimize Schedule"):
            try:
                optimization_params = {
                    'period': optimization_period,
                    'constraints': resource_constraints,
                    'goal': optimization_goal
                }
                
                if optimization_period == "Custom":
                    optimization_params['start_date'] = start_date.isoformat()
                    optimization_params['end_date'] = end_date.isoformat()
                
                optimized_schedule = services['task_scheduler'].optimize_schedule(optimization_params)
                
                if optimized_schedule:
                    st.success("Schedule optimized successfully!")
                    
                    # Display optimized schedule
                    schedule_df = pd.DataFrame(optimized_schedule.get('schedule', []))
                    if not schedule_df.empty:
                        st.dataframe(schedule_df, use_container_width=True)
                    
                    # Show optimization metrics
                    metrics = optimized_schedule.get('metrics', {})
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Total Time", f"{metrics.get('total_hours', 0):.1f} hours")
                    with col2:
                        st.metric("Efficiency Gain", f"{metrics.get('efficiency_gain', 0):.1f}%")
                    with col3:
                        st.metric("Cost Savings", f"${metrics.get('cost_savings', 0):.2f}")
            except Exception as e:
                st.error(f"Error optimizing schedule: {str(e)}")

def ai_advisor_page(services):
    st.header("AI-Powered Crop Advisor")
    
    tab1, tab2, tab3 = st.tabs(["Crop Recommendations", "Problem Diagnosis", "Optimization Advice"])
    
    with tab1:
        st.subheader("Get Crop Recommendations")
        
        col1, col2 = st.columns(2)
        
        with col1:
            soil_type = st.selectbox("Soil Type", 
                ["Clay", "Sandy", "Loam", "Silt", "Rocky", "Mixed"])
            climate_zone = st.selectbox("Climate Zone", 
                ["Tropical", "Subtropical", "Temperate", "Arid", "Mediterranean"])
            available_area = st.number_input("Available Area (hectares)", min_value=0.1, value=1.0)
        
        with col2:
            budget = st.number_input("Budget ($)", min_value=0, value=10000)
            experience_level = st.selectbox("Experience Level", 
                ["Beginner", "Intermediate", "Advanced", "Expert"])
            market_focus = st.selectbox("Market Focus", 
                ["Local Market", "Commercial", "Export", "Subsistence"])
        
        seasonal_preferences = st.multiselect("Seasonal Preferences", 
            ["Spring Planting", "Summer Crops", "Fall Harvest", "Winter Growing"])
        
        additional_context = st.text_area("Additional Context", 
            placeholder="Any specific requirements, constraints, or goals...")
        
        if st.button("Get AI Recommendations"):
            try:
                context = {
                    'soil_type': soil_type,
                    'climate_zone': climate_zone,
                    'area': available_area,
                    'budget': budget,
                    'experience': experience_level,
                    'market_focus': market_focus,
                    'seasons': seasonal_preferences,
                    'additional_context': additional_context
                }
                
                recommendations = services['ai_advisor'].get_crop_recommendations(context)
                
                if recommendations:
                    st.success("AI recommendations generated!")
                    
                    for i, rec in enumerate(recommendations):
                        with st.expander(f"Recommendation {i+1}: {rec.get('crop_name', 'Unknown')}"):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.write(f"**Suitability Score:** {rec.get('suitability_score', 'N/A')}/10")
                                st.write(f"**Expected Yield:** {rec.get('expected_yield', 'N/A')}")
                                st.write(f"**Investment Required:** ${rec.get('investment', 'N/A')}")
                            
                            with col2:
                                st.write(f"**Growing Season:** {rec.get('growing_season', 'N/A')}")
                                st.write(f"**Market Price:** ${rec.get('market_price', 'N/A')}/kg")
                                st.write(f"**ROI Estimate:** {rec.get('roi_estimate', 'N/A')}%")
                            
                            st.write(f"**Reasoning:** {rec.get('reasoning', 'No reasoning provided.')}")
                            
                            if rec.get('growing_tips'):
                                st.write("**Growing Tips:**")
                                for tip in rec['growing_tips']:
                                    st.write(f"• {tip}")
            except Exception as e:
                st.error(f"Error getting AI recommendations: {str(e)}")
    
    with tab2:
        st.subheader("Problem Diagnosis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            crop_name = st.text_input("Crop Name")
            problem_type = st.selectbox("Problem Type", 
                ["Disease", "Pest", "Nutrient Deficiency", "Water Stress", "Growth Issues", "Other"])
            
        with col2:
            severity = st.selectbox("Severity Level", ["Mild", "Moderate", "Severe", "Critical"])
            affected_area = st.slider("Affected Area (%)", 0, 100, 25)
        
        symptoms = st.text_area("Describe Symptoms", 
            placeholder="Describe what you're observing (leaf color, spots, wilting, etc.)")
        
        environmental_factors = st.text_area("Environmental Factors", 
            placeholder="Recent weather, irrigation changes, fertilizer applications, etc.")
        
        if st.button("Diagnose Problem"):
            try:
                problem_data = {
                    'crop_name': crop_name,
                    'problem_type': problem_type,
                    'severity': severity,
                    'affected_area': affected_area,
                    'symptoms': symptoms,
                    'environmental_factors': environmental_factors
                }
                
                diagnosis = services['ai_advisor'].diagnose_problem(problem_data)
                
                if diagnosis:
                    st.success("Problem diagnosed!")
                    
                    st.write(f"**Likely Cause:** {diagnosis.get('likely_cause', 'Unknown')}")
                    st.write(f"**Confidence:** {diagnosis.get('confidence', 'N/A')}%")
                    
                    if diagnosis.get('treatment_recommendations'):
                        st.write("**Treatment Recommendations:**")
                        for treatment in diagnosis['treatment_recommendations']:
                            st.write(f"• {treatment}")
                    
                    if diagnosis.get('prevention_tips'):
                        st.write("**Prevention Tips:**")
                        for tip in diagnosis['prevention_tips']:
                            st.write(f"• {tip}")
                    
                    if diagnosis.get('urgency_level'):
                        urgency_color = {
                            'Low': 'green',
                            'Medium': 'orange',
                            'High': 'red',
                            'Critical': 'darkred'
                        }.get(diagnosis['urgency_level'], 'gray')
                        
                        st.markdown(f"**Urgency Level:** :{urgency_color}[{diagnosis['urgency_level']}]")
            except Exception as e:
                st.error(f"Error diagnosing problem: {str(e)}")
    
    with tab3:
        st.subheader("Optimization Advice")
        
        optimization_area = st.selectbox("Optimization Area", 
            ["Water Usage", "Fertilizer Application", "Pest Management", 
             "Harvest Timing", "Overall Farm Efficiency"])
        
        current_practices = st.text_area("Current Practices", 
            placeholder="Describe your current approach to this area...")
        
        goals = st.text_area("Optimization Goals", 
            placeholder="What are you trying to achieve? (reduce costs, increase yield, etc.)")
        
        if st.button("Get Optimization Advice"):
            try:
                optimization_request = {
                    'area': optimization_area,
                    'current_practices': current_practices,
                    'goals': goals
                }
                
                advice = services['ai_advisor'].get_optimization_advice(optimization_request)
                
                if advice:
                    st.success("Optimization advice generated!")
                    
                    if advice.get('recommendations'):
                        st.write("**Recommendations:**")
                        for rec in advice['recommendations']:
                            st.write(f"• {rec}")
                    
                    if advice.get('implementation_steps'):
                        st.write("**Implementation Steps:**")
                        for i, step in enumerate(advice['implementation_steps'], 1):
                            st.write(f"{i}. {step}")
                    
                    if advice.get('expected_benefits'):
                        st.write("**Expected Benefits:**")
                        for benefit in advice['expected_benefits']:
                            st.write(f"• {benefit}")
                    
                    if advice.get('potential_risks'):
                        st.write("**Potential Risks to Consider:**")
                        for risk in advice['potential_risks']:
                            st.write(f"• {risk}")
            except Exception as e:
                st.error(f"Error getting optimization advice: {str(e)}")

def yield_prediction_page(services):
    st.header("Yield Prediction System")
    
    tab1, tab2 = st.tabs(["Make Prediction", "Historical Analysis"])
    
    with tab1:
        st.subheader("Crop Yield Prediction")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            crop_type = st.selectbox("Crop Type", 
                ["Wheat", "Corn", "Rice", "Soybeans", "Tomatoes", "Potatoes"])
            field_area = st.number_input("Field Area (hectares)", min_value=0.1, value=1.0)
            planting_date = st.date_input("Planting Date")
        
        with col2:
            soil_quality = st.slider("Soil Quality (1-10)", 1, 10, 7)
            irrigation_available = st.checkbox("Irrigation Available", value=True)
            fertilizer_type = st.selectbox("Fertilizer Type", 
                ["Organic", "Chemical", "Mixed", "None"])
        
        with col3:
            expected_rainfall = st.number_input("Expected Rainfall (mm)", min_value=0, value=500)
            average_temperature = st.number_input("Average Temperature (°C)", value=25.0)
            pest_control_level = st.selectbox("Pest Control", 
                ["None", "Basic", "Intermediate", "Advanced"])
        
        if st.button("Predict Yield"):
            try:
                prediction_params = {
                    'crop_type': crop_type,
                    'field_area': field_area,
                    'planting_date': planting_date.isoformat(),
                    'soil_quality': soil_quality,
                    'irrigation_available': irrigation_available,
                    'fertilizer_type': fertilizer_type,
                    'expected_rainfall': expected_rainfall,
                    'average_temperature': average_temperature,
                    'pest_control_level': pest_control_level
                }
                
                prediction = services['yield_predictor'].predict_yield(prediction_params)
                
                if prediction:
                    st.success("Yield prediction generated!")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Predicted Yield", f"{prediction.get('predicted_yield', 0):.1f} tons")
                    
                    with col2:
                        st.metric("Yield per Hectare", f"{prediction.get('yield_per_hectare', 0):.1f} t/ha")
                    
                    with col3:
                        st.metric("Confidence Level", f"{prediction.get('confidence', 0):.1f}%")
                    
                    with col4:
                        expected_revenue = prediction.get('predicted_yield', 0) * prediction.get('market_price', 0)
                        st.metric("Expected Revenue", f"${expected_revenue:.2f}")
                    
                    # Yield factors analysis
                    if prediction.get('yield_factors'):
                        st.subheader("Yield Impact Analysis")
                        factors_df = pd.DataFrame(prediction['yield_factors'])
                        fig = px.bar(factors_df, x='factor', y='impact', 
                                   title="Factors Affecting Yield Prediction")
                        st.plotly_chart(fig)
                    
                    # Recommendations for improving yield
                    if prediction.get('improvement_suggestions'):
                        st.subheader("Yield Improvement Suggestions")
                        for suggestion in prediction['improvement_suggestions']:
                            st.write(f"• {suggestion}")
            except Exception as e:
                st.error(f"Error generating yield prediction: {str(e)}")
    
    with tab2:
        st.subheader("Historical Yield Analysis")
        
        try:
            historical_data = services['yield_predictor'].get_historical_yields()
            
            if historical_data and not historical_data.empty:
                # Yield trends over time
                fig = px.line(historical_data, x='year', y='yield', color='crop_type',
                            title='Historical Yield Trends')
                st.plotly_chart(fig, use_container_width=True)
                
                # Yield comparison by crop
                avg_yields = historical_data.groupby('crop_type')['yield'].mean().reset_index()
                fig2 = px.bar(avg_yields, x='crop_type', y='yield',
                            title='Average Yield by Crop Type')
                st.plotly_chart(fig2, use_container_width=True)
                
                # Statistical summary
                st.subheader("Yield Statistics")
                st.dataframe(historical_data.describe())
            else:
                st.info("No historical yield data available.")
        except Exception as e:
            st.error(f"Error loading historical data: {str(e)}")

def irrigation_management_page(services):
    st.header("Irrigation Management System")
    
    tab1, tab2, tab3 = st.tabs(["Current Status", "Schedule Irrigation", "Water Analytics"])
    
    with tab1:
        st.subheader("Irrigation System Status")
        
        try:
            irrigation_status = services['irrigation_system'].get_current_status()
            
            if irrigation_status:
                # System overview
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Active Zones", irrigation_status.get('active_zones', 0))
                
                with col2:
                    st.metric("Water Flow Rate", f"{irrigation_status.get('flow_rate', 0):.1f} L/min")
                
                with col3:
                    st.metric("Pressure", f"{irrigation_status.get('pressure', 0):.1f} PSI")
                
                with col4:
                    st.metric("Daily Usage", f"{irrigation_status.get('daily_usage', 0):.0f} L")
                
                # Zone-wise status
                st.subheader("Zone Status")
                zones = irrigation_status.get('zones', [])
                
                for zone in zones:
                    with st.expander(f"Zone {zone.get('zone_id')}: {zone.get('field_name')}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            status_color = "green" if zone.get('status') == 'Active' else "gray"
                            st.markdown(f"**Status:** :{status_color}[{zone.get('status', 'Unknown')}]")
                            st.write(f"**Soil Moisture:** {zone.get('soil_moisture', 'N/A')}%")
                        
                        with col2:
                            st.write(f"**Last Irrigation:** {zone.get('last_irrigation', 'N/A')}")
                            st.write(f"**Duration:** {zone.get('duration', 0)} minutes")
                        
                        with col3:
                            st.write(f"**Water Used:** {zone.get('water_used', 0):.0f}L")
                            st.write(f"**Next Scheduled:** {zone.get('next_scheduled', 'N/A')}")
                        
                        if zone.get('status') != 'Active':
                            if st.button(f"Start Irrigation", key=f"start_{zone.get('zone_id')}"):
                                services['irrigation_system'].start_irrigation(zone.get('zone_id'))
                                st.success(f"Irrigation started for Zone {zone.get('zone_id')}")
                                st.rerun()
            else:
                st.info("Irrigation system status unavailable.")
        except Exception as e:
            st.error(f"Error loading irrigation status: {str(e)}")
    
    with tab2:
        st.subheader("Schedule Irrigation")
        
        col1, col2 = st.columns(2)
        
        with col1:
            zone_id = st.selectbox("Irrigation Zone", 
                ["Zone 1", "Zone 2", "Zone 3", "Zone 4", "Zone 5"])
            irrigation_method = st.selectbox("Irrigation Method", 
                ["Drip", "Sprinkler", "Flood", "Micro-spray"])
            duration = st.number_input("Duration (minutes)", min_value=1, max_value=480, value=30)
        
        with col2:
            start_time = st.time_input("Start Time")
            frequency = st.selectbox("Frequency", 
                ["Once", "Daily", "Every 2 days", "Every 3 days", "Weekly"])
            crop_type = st.selectbox("Crop Type", 
                ["Wheat", "Corn", "Rice", "Soybeans", "Tomatoes", "Potatoes"])
        
        # Advanced settings
        with st.expander("Advanced Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                soil_moisture_threshold = st.slider("Soil Moisture Threshold (%)", 0, 100, 30)
                weather_dependency = st.checkbox("Skip if raining", value=True)
            
            with col2:
                water_pressure = st.slider("Water Pressure (PSI)", 10, 50, 25)
                fertilizer_injection = st.checkbox("Include fertilizer injection")
        
        if st.button("Schedule Irrigation"):
            try:
                schedule_data = {
                    'zone_id': zone_id,
                    'method': irrigation_method,
                    'duration': duration,
                    'start_time': start_time.strftime("%H:%M"),
                    'frequency': frequency,
                    'crop_type': crop_type,
                    'soil_threshold': soil_moisture_threshold,
                    'weather_dependent': weather_dependency,
                    'pressure': water_pressure,
                    'fertilizer_injection': fertilizer_injection
                }
                
                schedule_id = services['irrigation_system'].schedule_irrigation(schedule_data)
                
                if schedule_id:
                    st.success(f"Irrigation scheduled successfully! Schedule ID: {schedule_id}")
                    
                    # Show water requirement calculation
                    water_calc = services['irrigation_system'].calculate_water_requirement(schedule_data)
                    if water_calc:
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Water Required", f"{water_calc.get('total_water', 0):.0f}L")
                        
                        with col2:
                            st.metric("Estimated Cost", f"${water_calc.get('estimated_cost', 0):.2f}")
                        
                        with col3:
                            st.metric("Efficiency Rating", f"{water_calc.get('efficiency', 0):.1f}%")
            except Exception as e:
                st.error(f"Error scheduling irrigation: {str(e)}")
    
    with tab3:
        st.subheader("Water Usage Analytics")
        
        try:
            analytics_data = services['irrigation_system'].get_water_analytics()
            
            if analytics_data:
                # Usage overview
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Monthly Usage", f"{analytics_data.get('monthly_usage', 0):.0f}L")
                
                with col2:
                    st.metric("Average Daily", f"{analytics_data.get('daily_average', 0):.0f}L")
                
                with col3:
                    st.metric("Efficiency Score", f"{analytics_data.get('efficiency_score', 0):.1f}%")
                
                # Usage trends
                if analytics_data.get('usage_history'):
                    usage_df = pd.DataFrame(analytics_data['usage_history'])
                    fig = px.line(usage_df, x='date', y='water_used',
                                title='Daily Water Usage Trend')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Zone comparison
                if analytics_data.get('zone_usage'):
                    zone_df = pd.DataFrame(analytics_data['zone_usage'])
                    fig2 = px.bar(zone_df, x='zone', y='usage',
                                title='Water Usage by Zone')
                    st.plotly_chart(fig2, use_container_width=True)
                
                # Cost analysis
                st.subheader("Cost Analysis")
                cost_data = analytics_data.get('cost_analysis', {})
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Monthly Cost", f"${cost_data.get('monthly_cost', 0):.2f}")
                
                with col2:
                    st.metric("Cost per Hectare", f"${cost_data.get('cost_per_hectare', 0):.2f}")
                
                with col3:
                    potential_savings = cost_data.get('potential_savings', 0)
                    st.metric("Potential Savings", f"${potential_savings:.2f}")
            else:
                st.info("No water usage analytics available.")
        except Exception as e:
            st.error(f"Error loading water analytics: {str(e)}")

def pest_management_page(services):
    st.header("Pest Management System")
    
    tab1, tab2, tab3 = st.tabs(["Pest Monitoring", "Treatment Scheduling", "Disease Alerts"])
    
    with tab1:
        st.subheader("Current Pest Status")
        
        try:
            pest_status = services['pest_manager'].get_current_pest_status()
            
            if pest_status:
                # Alert summary
                alert_levels = pest_status.get('alert_levels', {})
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Critical Alerts", alert_levels.get('critical', 0), 
                             delta_color="inverse")
                
                with col2:
                    st.metric("High Priority", alert_levels.get('high', 0))
                
                with col3:
                    st.metric("Medium Priority", alert_levels.get('medium', 0))
                
                with col4:
                    st.metric("Low Priority", alert_levels.get('low', 0))
                
                # Active pest issues
                st.subheader("Active Pest Issues")
                active_issues = pest_status.get('active_issues', [])
                
                for issue in active_issues:
                    severity_color = {
                        'Critical': 'red',
                        'High': 'orange', 
                        'Medium': 'yellow',
                        'Low': 'green'
                    }.get(issue.get('severity'), 'gray')
                    
                    with st.expander(f"{issue.get('pest_name')} - :{severity_color}[{issue.get('severity')}]"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Field:** {issue.get('field_name', 'N/A')}")
                            st.write(f"**Crop Affected:** {issue.get('crop_type', 'N/A')}")
                            st.write(f"**First Detected:** {issue.get('first_detected', 'N/A')}")
                        
                        with col2:
                            st.write(f"**Affected Area:** {issue.get('affected_area', 'N/A')}%")
                            st.write(f"**Population Level:** {issue.get('population_level', 'N/A')}")
                            st.write(f"**Weather Risk:** {issue.get('weather_risk', 'N/A')}")
                        
                        st.write(f"**Description:** {issue.get('description', 'No description available.')}")
                        
                        if issue.get('treatment_recommendations'):
                            st.write("**Recommended Treatments:**")
                            for treatment in issue['treatment_recommendations']:
                                st.write(f"• {treatment}")
            else:
                st.info("No pest monitoring data available.")
        except Exception as e:
            st.error(f"Error loading pest status: {str(e)}")
    
    with tab2:
        st.subheader("Schedule Pest Treatment")
        
        col1, col2 = st.columns(2)
        
        with col1:
            field_name = st.selectbox("Select Field", 
                ["Field A", "Field B", "Field C", "Field D"])
            pest_type = st.selectbox("Pest Type", 
                ["Aphids", "Caterpillars", "Beetles", "Mites", "Thrips", 
                 "Whiteflies", "Nematodes", "Slugs", "Other"])
            treatment_type = st.selectbox("Treatment Type", 
                ["Biological Control", "Chemical Spray", "Integrated Approach", 
                 "Organic Treatment", "Preventive Measure"])
        
        with col2:
            severity = st.selectbox("Infestation Severity", 
                ["Light", "Moderate", "Heavy", "Severe"])
            application_method = st.selectbox("Application Method", 
                ["Ground Spray", "Aerial Application", "Targeted Spot Treatment", 
                 "Soil Application", "Foliar Treatment"])
            treatment_date = st.date_input("Treatment Date")
        
        # Treatment details
        st.subheader("Treatment Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            product_name = st.text_input("Product/Chemical Name")
            concentration = st.text_input("Concentration/Dosage")
            coverage_area = st.number_input("Coverage Area (hectares)", min_value=0.1, value=1.0)
        
        with col2:
            weather_conditions = st.multiselect("Required Weather Conditions", 
                ["No Wind", "Low Humidity", "No Rain Forecast", "Moderate Temperature"])
            ppe_required = st.multiselect("PPE Required", 
                ["Respirator", "Protective Suit", "Gloves", "Eye Protection", "Boots"])
            re_entry_period = st.number_input("Re-entry Period (hours)", min_value=0, value=24)
        
        notes = st.text_area("Additional Notes")
        
        if st.button("Schedule Treatment"):
            try:
                treatment_data = {
                    'field_name': field_name,
                    'pest_type': pest_type,
                    'treatment_type': treatment_type,
                    'severity': severity,
                    'application_method': application_method,
                    'treatment_date': treatment_date.isoformat(),
                    'product_name': product_name,
                    'concentration': concentration,
                    'coverage_area': coverage_area,
                    'weather_conditions': weather_conditions,
                    'ppe_required': ppe_required,
                    're_entry_period': re_entry_period,
                    'notes': notes
                }
                
                treatment_id = services['pest_manager'].schedule_treatment(treatment_data)
                
                if treatment_id:
                    st.success(f"Treatment scheduled successfully! Treatment ID: {treatment_id}")
                    
                    # Show treatment cost estimate
                    cost_estimate = services['pest_manager'].estimate_treatment_cost(treatment_data)
                    if cost_estimate:
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Estimated Cost", f"${cost_estimate.get('total_cost', 0):.2f}")
                        
                        with col2:
                            st.metric("Cost per Hectare", f"${cost_estimate.get('cost_per_hectare', 0):.2f}")
                        
                        with col3:
                            st.metric("Expected Effectiveness", f"{cost_estimate.get('effectiveness', 0)}%")
            except Exception as e:
                st.error(f"Error scheduling treatment: {str(e)}")
    
    with tab3:
        st.subheader("Disease and Pest Alerts")
        
        try:
            alerts = services['pest_manager'].get_current_alerts()
            
            if alerts:
                # Weather-based risk assessment
                weather_alerts = alerts.get('weather_alerts', [])
                if weather_alerts:
                    st.subheader("Weather-Based Risk Alerts")
                    for alert in weather_alerts:
                        alert_type = "error" if alert.get('risk_level') == 'High' else "warning"
                        getattr(st, alert_type)(f"⚠️ {alert.get('message', 'Unknown alert')}")
                
                # Disease pressure alerts
                disease_alerts = alerts.get('disease_alerts', [])
                if disease_alerts:
                    st.subheader("Disease Pressure Alerts")
                    for alert in disease_alerts:
                        with st.expander(f"Disease Alert: {alert.get('disease_name')}"):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.write(f"**Risk Level:** {alert.get('risk_level', 'N/A')}")
                                st.write(f"**Affected Crops:** {', '.join(alert.get('affected_crops', []))}")
                            
                            with col2:
                                st.write(f"**Weather Factor:** {alert.get('weather_factor', 'N/A')}")
                                st.write(f"**Recommended Action:** {alert.get('recommended_action', 'N/A')}")
                            
                            st.write(f"**Details:** {alert.get('details', 'No additional details.')}")
                
                # Spray recommendations
                spray_recommendations = alerts.get('spray_recommendations', [])
                if spray_recommendations:
                    st.subheader("Spray Schedule Recommendations")
                    for rec in spray_recommendations:
                        with st.expander(f"Spray Recommendation: {rec.get('target_pest')}"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.write(f"**Optimal Date:** {rec.get('optimal_date', 'N/A')}")
                                st.write(f"**Weather Window:** {rec.get('weather_window', 'N/A')}")
                            
                            with col2:
                                st.write(f"**Spray Type:** {rec.get('spray_type', 'N/A')}")
                                st.write(f"**Application Rate:** {rec.get('application_rate', 'N/A')}")
                            
                            with col3:
                                st.write(f"**Wind Conditions:** {rec.get('wind_conditions', 'N/A')}")
                                st.write(f"**Temperature Range:** {rec.get('temperature_range', 'N/A')}")
            else:
                st.success("No current pest or disease alerts! ✅")
                
        except Exception as e:
            st.error(f"Error loading alerts: {str(e)}")

def analytics_reports_page(services):
    st.header("Analytics & Reports Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["Farm Performance", "Resource Efficiency", "ROI Analysis"])
    
    with tab1:
        st.subheader("Farm Performance Analytics")
        
        try:
            performance_data = services['analytics_dashboard'].get_farm_performance()
            
            if performance_data:
                # Key performance indicators
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Yield", f"{performance_data.get('total_yield', 0):.1f} tons",
                             delta=f"{performance_data.get('yield_change', 0):.1f}%")
                
                with col2:
                    st.metric("Average Efficiency", f"{performance_data.get('efficiency', 0):.1f}%",
                             delta=f"{performance_data.get('efficiency_change', 0):.1f}%")
                
                with col3:
                    st.metric("Resource Utilization", f"{performance_data.get('resource_utilization', 0):.1f}%")
                
                with col4:
                    st.metric("Cost Savings", f"${performance_data.get('cost_savings', 0):.2f}")
                
                # Yield comparison by field
                if performance_data.get('field_yields'):
                    st.subheader("Yield Comparison by Field")
                    yield_df = pd.DataFrame(performance_data['field_yields'])
                    fig = px.bar(yield_df, x='field_name', y='yield_per_hectare',
                               color='crop_type', title='Yield Performance by Field')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Crop health metrics
                if performance_data.get('health_metrics'):
                    st.subheader("Crop Health Metrics")
                    health_df = pd.DataFrame(performance_data['health_metrics'])
                    
                    fig = make_subplots(rows=2, cols=2, 
                                      subplot_titles=('Growth Rate', 'Pest Pressure', 
                                                    'Disease Incidence', 'Nutrient Status'))
                    
                    # Add traces for each metric
                    fig.add_trace(go.Scatter(x=health_df['date'], y=health_df['growth_rate'], 
                                           name='Growth Rate'), row=1, col=1)
                    fig.add_trace(go.Scatter(x=health_df['date'], y=health_df['pest_pressure'], 
                                           name='Pest Pressure'), row=1, col=2)
                    fig.add_trace(go.Scatter(x=health_df['date'], y=health_df['disease_incidence'], 
                                           name='Disease Incidence'), row=2, col=1)
                    fig.add_trace(go.Scatter(x=health_df['date'], y=health_df['nutrient_status'], 
                                           name='Nutrient Status'), row=2, col=2)
                    
                    fig.update_layout(height=600, showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Performance analytics data unavailable.")
                
        except Exception as e:
            st.error(f"Error loading performance analytics: {str(e)}")
    
    with tab2:
        st.subheader("Resource Efficiency Analysis")
        
        try:
            efficiency_data = services['analytics_dashboard'].get_resource_efficiency()
            
            if efficiency_data:
                # Efficiency metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Water Efficiency", f"{efficiency_data.get('water_efficiency', 0):.1f}%")
                    st.metric("Water Usage", f"{efficiency_data.get('total_water_used', 0):.0f}L")
                
                with col2:
                    st.metric("Fertilizer Efficiency", f"{efficiency_data.get('fertilizer_efficiency', 0):.1f}%")
                    st.metric("Fertilizer Usage", f"{efficiency_data.get('total_fertilizer_used', 0):.1f}kg")
                
                with col3:
                    st.metric("Labor Efficiency", f"{efficiency_data.get('labor_efficiency', 0):.1f}%")
                    st.metric("Labor Hours", f"{efficiency_data.get('total_labor_hours', 0):.0f}h")
                
                # Resource usage trends
                if efficiency_data.get('usage_trends'):
                    st.subheader("Resource Usage Trends")
                    trends_df = pd.DataFrame(efficiency_data['usage_trends'])
                    
                    fig = px.line(trends_df, x='date', y=['water_usage', 'fertilizer_usage', 'labor_hours'],
                                title='Resource Usage Over Time')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Efficiency heatmap
                if efficiency_data.get('field_efficiency'):
                    st.subheader("Field Efficiency Heatmap")
                    efficiency_matrix = pd.DataFrame(efficiency_data['field_efficiency'])
                    fig = px.imshow(efficiency_matrix, text_auto=True, aspect="auto",
                                  title="Resource Efficiency by Field")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Resource efficiency data unavailable.")
                
        except Exception as e:
            st.error(f"Error loading efficiency analytics: {str(e)}")
    
    with tab3:
        st.subheader("Return on Investment (ROI) Analysis")
        
        try:
            roi_data = services['analytics_dashboard'].get_roi_analysis()
            
            if roi_data:
                # ROI overview
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Overall ROI", f"{roi_data.get('overall_roi', 0):.1f}%",
                             delta=f"{roi_data.get('roi_change', 0):.1f}%")
                
                with col2:
                    st.metric("Total Revenue", f"${roi_data.get('total_revenue', 0):.2f}")
                
                with col3:
                    st.metric("Total Costs", f"${roi_data.get('total_costs', 0):.2f}")
                
                with col4:
                    st.metric("Net Profit", f"${roi_data.get('net_profit', 0):.2f}")
                
                # ROI by crop type
                if roi_data.get('crop_roi'):
                    st.subheader("ROI by Crop Type")
                    crop_roi_df = pd.DataFrame(roi_data['crop_roi'])
                    fig = px.bar(crop_roi_df, x='crop_type', y='roi_percentage',
                               title='Return on Investment by Crop Type')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Cost breakdown
                if roi_data.get('cost_breakdown'):
                    st.subheader("Cost Breakdown")
                    cost_df = pd.DataFrame(roi_data['cost_breakdown'])
                    fig = px.pie(cost_df, values='amount', names='category',
                               title='Farm Operating Costs Breakdown')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Revenue streams
                if roi_data.get('revenue_streams'):
                    st.subheader("Revenue Streams")
                    revenue_df = pd.DataFrame(roi_data['revenue_streams'])
                    fig = px.treemap(revenue_df, path=['category', 'subcategory'], values='amount',
                                   title='Revenue Sources')
                    st.plotly_chart(fig, use_container_width=True)
                
                # Investment recommendations
                if roi_data.get('investment_recommendations'):
                    st.subheader("Investment Recommendations")
                    for rec in roi_data['investment_recommendations']:
                        with st.expander(f"Investment: {rec.get('investment_type')}"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.write(f"**Initial Cost:** ${rec.get('initial_cost', 0):.2f}")
                                st.write(f"**Expected ROI:** {rec.get('expected_roi', 0):.1f}%")
                            
                            with col2:
                                st.write(f"**Payback Period:** {rec.get('payback_period', 0)} months")
                                st.write(f"**Risk Level:** {rec.get('risk_level', 'N/A')}")
                            
                            with col3:
                                st.write(f"**Priority:** {rec.get('priority', 'N/A')}")
                                st.write(f"**Confidence:** {rec.get('confidence', 0)}%")
                            
                            st.write(f"**Description:** {rec.get('description', 'No description available.')}")
            else:
                st.info("ROI analysis data unavailable.")
                
        except Exception as e:
            st.error(f"Error loading ROI analysis: {str(e)}")

if __name__ == "__main__":
    main()
