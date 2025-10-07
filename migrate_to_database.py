import json
import os
from datetime import datetime
from database import (
    init_database, get_session,
    Field, FieldConnection, IrrigationZone, IrrigationSchedule, WaterUsageHistory,
    Task, PestRecord, TreatmentSchedule, OptimizationHistory, YieldHistory, AIAdviceHistory
)

def migrate_fields_data():
    """Migrate fields data from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('fields_data.json'):
            with open('fields_data.json', 'r') as f:
                data = json.load(f)
                
                # Migrate fields
                for field_data in data.get('fields', []):
                    field = Field(
                        id=field_data['id'],
                        name=field_data['name'],
                        area=field_data['area'],
                        latitude=field_data['latitude'],
                        longitude=field_data['longitude'],
                        soil_type=field_data.get('soil_type'),
                        irrigation_type=field_data.get('irrigation_type'),
                        crop_type=field_data.get('crop_type'),
                        planting_date=field_data.get('planting_date'),
                        expected_harvest=field_data.get('expected_harvest'),
                        created_date=datetime.fromisoformat(field_data.get('created_date', datetime.now().isoformat()))
                    )
                    session.merge(field)
                
                # Migrate connections
                for conn_data in data.get('connections', []):
                    connection = FieldConnection(
                        from_field_id=conn_data['from'],
                        to_field_id=conn_data['to'],
                        connection_type=conn_data.get('type'),
                        distance=conn_data.get('distance', 0)
                    )
                    session.add(connection)
                
                session.commit()
                print(f"Migrated {len(data.get('fields', []))} fields and {len(data.get('connections', []))} connections")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating fields: {e}")
    finally:
        session.close()

def migrate_irrigation_data():
    """Migrate irrigation data from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('irrigation_data.json'):
            with open('irrigation_data.json', 'r') as f:
                data = json.load(f)
                
                # Migrate zone status
                for zone_id, zone_data in data.get('zone_status', {}).items():
                    zone = IrrigationZone(
                        zone_id=zone_id,
                        field_id=zone_data.get('field_id'),
                        field_name=zone_data.get('field_name'),
                        crop_type=zone_data.get('crop_type'),
                        area=zone_data.get('area', 0),
                        status=zone_data.get('status', 'Inactive'),
                        soil_moisture=zone_data.get('soil_moisture', 0),
                        last_irrigation=datetime.fromisoformat(zone_data['last_irrigation']) if zone_data.get('last_irrigation') else None,
                        duration=zone_data.get('duration', 0),
                        water_used=zone_data.get('water_used', 0),
                        next_scheduled=datetime.fromisoformat(zone_data['next_scheduled']) if zone_data.get('next_scheduled') else None,
                        irrigation_method=zone_data.get('irrigation_method', 'Drip'),
                        flow_rate=zone_data.get('flow_rate', 50),
                        pressure=zone_data.get('pressure', 25)
                    )
                    session.merge(zone)
                
                # Migrate schedules
                for schedule_data in data.get('schedules', []):
                    schedule = IrrigationSchedule(
                        schedule_id=schedule_data['schedule_id'],
                        zone_id=schedule_data['zone_id'],
                        method=schedule_data.get('method'),
                        duration=schedule_data.get('duration', 30),
                        start_time=schedule_data.get('start_time'),
                        frequency=schedule_data.get('frequency'),
                        crop_type=schedule_data.get('crop_type'),
                        soil_threshold=schedule_data.get('soil_threshold', 30),
                        weather_dependent=schedule_data.get('weather_dependent', True),
                        pressure=schedule_data.get('pressure', 25),
                        fertilizer_injection=schedule_data.get('fertilizer_injection', False),
                        estimated_water=schedule_data.get('estimated_water', 0),
                        estimated_cost=schedule_data.get('estimated_cost', 0),
                        efficiency_rating=schedule_data.get('efficiency_rating', 75),
                        status=schedule_data.get('status', 'Active'),
                        created_date=datetime.fromisoformat(schedule_data.get('created_date', datetime.now().isoformat()))
                    )
                    session.merge(schedule)
                
                # Migrate water usage history
                for usage_data in data.get('usage_history', []):
                    usage = WaterUsageHistory(
                        zone_id=usage_data['zone_id'],
                        action=usage_data['action'],
                        timestamp=datetime.fromisoformat(usage_data['timestamp']),
                        water_used=usage_data.get('water_used', 0)
                    )
                    session.add(usage)
                
                session.commit()
                print(f"Migrated {len(data.get('zone_status', {}))} zones, {len(data.get('schedules', []))} schedules, {len(data.get('usage_history', []))} usage records")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating irrigation data: {e}")
    finally:
        session.close()

def migrate_tasks_data():
    """Migrate tasks data from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('tasks_data.json'):
            with open('tasks_data.json', 'r') as f:
                data = json.load(f)
                
                # Migrate active tasks
                for task_data in data.get('active_tasks', []):
                    task = Task(
                        task_id=task_data['task_id'],
                        task_name=task_data['task_name'],
                        task_type=task_data['task_type'],
                        field_id=task_data.get('field_id'),
                        priority=task_data['priority'],
                        due_date=datetime.fromisoformat(task_data['due_date'].replace('Z', '+00:00').replace('+00:00', '')) if task_data.get('due_date') else None,
                        hours=task_data.get('hours', 1.0),
                        description=task_data.get('description', ''),
                        status=task_data.get('status', 'Pending'),
                        created_date=datetime.fromisoformat(task_data.get('created_date', datetime.now().isoformat())),
                        completed_date=datetime.fromisoformat(task_data['completed_date']) if task_data.get('completed_date') else None,
                        dependencies=task_data.get('dependencies', [])
                    )
                    session.merge(task)
                
                session.commit()
                print(f"Migrated {len(data.get('active_tasks', []))} tasks")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating tasks: {e}")
    finally:
        session.close()

def migrate_pest_data():
    """Migrate pest data from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('pest_data.json'):
            with open('pest_data.json', 'r') as f:
                data = json.load(f)
                
                # Migrate pest records
                for pest_data in data.get('pest_data', []):
                    pest = PestRecord(
                        issue_id=pest_data['issue_id'],
                        pest_name=pest_data['pest_name'],
                        field_id=pest_data.get('field_id'),
                        field_name=pest_data['field_name'],
                        crop_type=pest_data['crop_type'],
                        severity=pest_data['severity'],
                        affected_area=pest_data.get('affected_area', 0),
                        population_level=pest_data.get('population_level'),
                        first_detected=datetime.fromisoformat(pest_data['first_detected']),
                        weather_risk=pest_data.get('weather_risk'),
                        description=pest_data.get('description', ''),
                        treatment_recommendations=pest_data.get('treatment_recommendations', [])
                    )
                    session.merge(pest)
                
                # Migrate treatment schedules
                for treatment_data in data.get('treatment_schedules', []):
                    treatment = TreatmentSchedule(
                        treatment_id=treatment_data['treatment_id'],
                        pest_issue_id=treatment_data.get('pest_issue_id'),
                        field_name=treatment_data['field_name'],
                        pest_type=treatment_data.get('pest_type'),
                        treatment_type=treatment_data.get('treatment_type'),
                        severity=treatment_data.get('severity'),
                        application_method=treatment_data.get('application_method'),
                        treatment_date=datetime.fromisoformat(treatment_data['treatment_date']) if treatment_data.get('treatment_date') else None,
                        product_name=treatment_data.get('product_name'),
                        concentration=treatment_data.get('concentration'),
                        coverage_area=treatment_data.get('coverage_area', 0),
                        weather_conditions=treatment_data.get('weather_conditions', []),
                        ppe_required=treatment_data.get('ppe_required', []),
                        re_entry_period=treatment_data.get('re_entry_period', 24),
                        notes=treatment_data.get('notes', ''),
                        status=treatment_data.get('status', 'Scheduled'),
                        created_date=datetime.fromisoformat(treatment_data.get('created_date', datetime.now().isoformat()))
                    )
                    session.merge(treatment)
                
                session.commit()
                print(f"Migrated {len(data.get('pest_data', []))} pest records and {len(data.get('treatment_schedules', []))} treatments")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating pest data: {e}")
    finally:
        session.close()

def migrate_optimization_history():
    """Migrate optimization history from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('optimization_history.json'):
            with open('optimization_history.json', 'r') as f:
                data = json.load(f)
                
                for opt_data in data:
                    opt = OptimizationHistory(
                        optimization_type=opt_data['type'],
                        result=opt_data.get('result', {}),
                        timestamp=datetime.fromisoformat(opt_data['timestamp'])
                    )
                    session.add(opt)
                
                session.commit()
                print(f"Migrated {len(data)} optimization records")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating optimization history: {e}")
    finally:
        session.close()

def migrate_yield_history():
    """Migrate yield history from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('historical_yields.json'):
            with open('historical_yields.json', 'r') as f:
                data = json.load(f)
                
                for yield_data in data:
                    yield_record = YieldHistory(
                        year=yield_data['year'],
                        crop_type=yield_data['crop_type'],
                        field_id=yield_data['field_id'],
                        yield_value=yield_data['yield'],
                        area=yield_data.get('area', 0),
                        avg_temperature=yield_data.get('avg_temperature', 0),
                        total_rainfall=yield_data.get('total_rainfall', 0),
                        humidity=yield_data.get('humidity', 0),
                        soil_quality=yield_data.get('soil_quality', 0),
                        ph_level=yield_data.get('ph_level', 0),
                        organic_matter=yield_data.get('organic_matter', 0),
                        irrigation=yield_data.get('irrigation', 0),
                        fertilizer_amount=yield_data.get('fertilizer_amount', 0),
                        pest_control_level=yield_data.get('pest_control_level', 0)
                    )
                    session.add(yield_record)
                
                session.commit()
                print(f"Migrated {len(data)} yield history records")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating yield history: {e}")
    finally:
        session.close()

def migrate_ai_advice_history():
    """Migrate AI advice history from JSON to database"""
    session = get_session()
    
    try:
        if os.path.exists('ai_advice_history.json'):
            with open('ai_advice_history.json', 'r') as f:
                data = json.load(f)
                
                for advice_data in data:
                    advice = AIAdviceHistory(
                        advice_type=advice_data['type'],
                        context=advice_data.get('context', {}),
                        recommendations=advice_data.get('recommendations', {}),
                        timestamp=datetime.fromisoformat(advice_data['timestamp'])
                    )
                    session.add(advice)
                
                session.commit()
                print(f"Migrated {len(data)} AI advice records")
    
    except Exception as e:
        session.rollback()
        print(f"Error migrating AI advice history: {e}")
    finally:
        session.close()

def run_migration():
    """Run all migrations"""
    print("Starting database migration...")
    
    # Initialize database and create tables
    print("\nCreating database tables...")
    init_database()
    
    # Run migrations
    print("\nMigrating fields data...")
    migrate_fields_data()
    
    print("\nMigrating irrigation data...")
    migrate_irrigation_data()
    
    print("\nMigrating tasks data...")
    migrate_tasks_data()
    
    print("\nMigrating pest data...")
    migrate_pest_data()
    
    print("\nMigrating optimization history...")
    migrate_optimization_history()
    
    print("\nMigrating yield history...")
    migrate_yield_history()
    
    print("\nMigrating AI advice history...")
    migrate_ai_advice_history()
    
    print("\nMigration completed successfully!")

if __name__ == "__main__":
    run_migration()
