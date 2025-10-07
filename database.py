import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class Field(Base):
    __tablename__ = 'fields'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    area = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    soil_type = Column(String)
    irrigation_type = Column(String)
    crop_type = Column(String)
    planting_date = Column(String)
    expected_harvest = Column(String)
    created_date = Column(DateTime, default=datetime.now)
    updated_date = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    connections = relationship("FieldConnection", foreign_keys="FieldConnection.from_field_id", backref="from_field")
    irrigation_zones = relationship("IrrigationZone", back_populates="field")
    tasks = relationship("Task", back_populates="field")
    pest_records = relationship("PestRecord", back_populates="field")

class FieldConnection(Base):
    __tablename__ = 'field_connections'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    from_field_id = Column(String, ForeignKey('fields.id'), nullable=False)
    to_field_id = Column(String, ForeignKey('fields.id'), nullable=False)
    connection_type = Column(String)
    distance = Column(Float)
    created_date = Column(DateTime, default=datetime.now)

class IrrigationZone(Base):
    __tablename__ = 'irrigation_zones'
    
    zone_id = Column(String, primary_key=True)
    field_id = Column(String, ForeignKey('fields.id'))
    field_name = Column(String)
    crop_type = Column(String)
    area = Column(Float)
    status = Column(String, default='Inactive')
    soil_moisture = Column(Float)
    last_irrigation = Column(DateTime)
    duration = Column(Float, default=0)
    water_used = Column(Float, default=0)
    next_scheduled = Column(DateTime, nullable=True)
    irrigation_method = Column(String, default='Drip')
    flow_rate = Column(Float)
    pressure = Column(Float)
    
    # Relationship
    field = relationship("Field", back_populates="irrigation_zones")
    schedules = relationship("IrrigationSchedule", back_populates="zone")
    water_usage = relationship("WaterUsageHistory", back_populates="zone")

class IrrigationSchedule(Base):
    __tablename__ = 'irrigation_schedules'
    
    schedule_id = Column(String, primary_key=True)
    zone_id = Column(String, ForeignKey('irrigation_zones.zone_id'))
    method = Column(String)
    duration = Column(Float)
    start_time = Column(String)
    frequency = Column(String)
    crop_type = Column(String)
    soil_threshold = Column(Float)
    weather_dependent = Column(Boolean, default=True)
    pressure = Column(Float)
    fertilizer_injection = Column(Boolean, default=False)
    estimated_water = Column(Float)
    estimated_cost = Column(Float)
    efficiency_rating = Column(Float)
    status = Column(String, default='Active')
    created_date = Column(DateTime, default=datetime.now)
    
    # Relationship
    zone = relationship("IrrigationZone", back_populates="schedules")

class WaterUsageHistory(Base):
    __tablename__ = 'water_usage_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_id = Column(String, ForeignKey('irrigation_zones.zone_id'))
    action = Column(String)
    timestamp = Column(DateTime, default=datetime.now)
    water_used = Column(Float)
    
    # Relationship
    zone = relationship("IrrigationZone", back_populates="water_usage")
    
    __table_args__ = (
        Index('idx_zone_timestamp', 'zone_id', 'timestamp'),
    )

class Task(Base):
    __tablename__ = 'tasks'
    
    task_id = Column(String, primary_key=True)
    task_name = Column(String, nullable=False)
    task_type = Column(String, nullable=False)
    field_id = Column(String, ForeignKey('fields.id'), nullable=True)
    priority = Column(String, nullable=False)
    due_date = Column(DateTime)
    hours = Column(Float)
    description = Column(Text)
    status = Column(String, default='Pending')
    created_date = Column(DateTime, default=datetime.now)
    completed_date = Column(DateTime, nullable=True)
    dependencies = Column(JSON)
    
    # Relationship
    field = relationship("Field", back_populates="tasks")
    
    __table_args__ = (
        Index('idx_status_priority', 'status', 'priority'),
        Index('idx_due_date', 'due_date'),
    )

class PestRecord(Base):
    __tablename__ = 'pest_records'
    
    issue_id = Column(String, primary_key=True)
    pest_name = Column(String, nullable=False)
    field_id = Column(String, ForeignKey('fields.id'))
    field_name = Column(String)
    crop_type = Column(String)
    severity = Column(String)
    affected_area = Column(Float)
    population_level = Column(String)
    first_detected = Column(DateTime)
    weather_risk = Column(String)
    description = Column(Text)
    treatment_recommendations = Column(JSON)
    created_date = Column(DateTime, default=datetime.now)
    
    # Relationship
    field = relationship("Field", back_populates="pest_records")
    treatments = relationship("TreatmentSchedule", back_populates="pest_record")

class TreatmentSchedule(Base):
    __tablename__ = 'treatment_schedules'
    
    treatment_id = Column(String, primary_key=True)
    pest_issue_id = Column(String, ForeignKey('pest_records.issue_id'), nullable=True)
    field_name = Column(String)
    pest_type = Column(String)
    treatment_type = Column(String)
    severity = Column(String)
    application_method = Column(String)
    treatment_date = Column(DateTime)
    product_name = Column(String)
    concentration = Column(String)
    coverage_area = Column(Float)
    weather_conditions = Column(JSON)
    ppe_required = Column(JSON)
    re_entry_period = Column(Float)
    notes = Column(Text)
    status = Column(String, default='Scheduled')
    created_date = Column(DateTime, default=datetime.now)
    
    # Relationship
    pest_record = relationship("PestRecord", back_populates="treatments")

class OptimizationHistory(Base):
    __tablename__ = 'optimization_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    optimization_type = Column(String, nullable=False)
    result = Column(JSON)
    timestamp = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_opt_type_timestamp', 'optimization_type', 'timestamp'),
    )

class YieldHistory(Base):
    __tablename__ = 'yield_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    year = Column(Integer, nullable=False)
    crop_type = Column(String, nullable=False)
    field_id = Column(String)
    yield_value = Column(Float, nullable=False)
    area = Column(Float)
    avg_temperature = Column(Float)
    total_rainfall = Column(Float)
    humidity = Column(Float)
    soil_quality = Column(Integer)
    ph_level = Column(Float)
    organic_matter = Column(Float)
    irrigation = Column(Integer)
    fertilizer_amount = Column(Float)
    pest_control_level = Column(Integer)
    created_date = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_crop_year', 'crop_type', 'year'),
    )

class AIAdviceHistory(Base):
    __tablename__ = 'ai_advice_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    advice_type = Column(String, nullable=False)
    context = Column(JSON)
    recommendations = Column(JSON)
    timestamp = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_advice_type_timestamp', 'advice_type', 'timestamp'),
    )

class AnalyticsData(Base):
    __tablename__ = 'analytics_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    data_type = Column(String, nullable=False)
    data_content = Column(JSON)
    timestamp = Column(DateTime, default=datetime.now)
    
    __table_args__ = (
        Index('idx_analytics_type_timestamp', 'data_type', 'timestamp'),
    )

# Database connection setup
def get_database_engine():
    """Create and return database engine"""
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise ValueError("DATABASE_URL environment variable not set")
    
    engine = create_engine(database_url, echo=False)
    return engine

def create_tables():
    """Create all tables in the database"""
    engine = get_database_engine()
    Base.metadata.create_all(engine)
    return engine

def get_session():
    """Get a database session"""
    engine = get_database_engine()
    Session = sessionmaker(bind=engine)
    return Session()

def init_database():
    """Initialize database with tables"""
    try:
        engine = create_tables()
        print("Database tables created successfully")
        return engine
    except Exception as e:
        print(f"Error initializing database: {e}")
        raise
