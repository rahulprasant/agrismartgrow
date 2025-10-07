from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class CropType(Enum):
    WHEAT = "Wheat"
    CORN = "Corn"
    RICE = "Rice"
    SOYBEANS = "Soybeans"
    TOMATOES = "Tomatoes"
    POTATOES = "Potatoes"
    COTTON = "Cotton"

class IrrigationType(Enum):
    DRIP = "Drip"
    SPRINKLER = "Sprinkler"
    FLOOD = "Flood"
    MANUAL = "Manual"

class SoilType(Enum):
    CLAY = "Clay"
    SANDY = "Sandy"
    LOAM = "Loam"
    SILT = "Silt"
    ROCKY = "Rocky"

class TaskType(Enum):
    PLANTING = "Planting"
    IRRIGATION = "Irrigation"
    FERTILIZING = "Fertilizing"
    HARVESTING = "Harvesting"
    PEST_CONTROL = "Pest Control"
    SOIL_TESTING = "Soil Testing"
    EQUIPMENT_MAINTENANCE = "Equipment Maintenance"
    WEEDING = "Weeding"

class Priority(Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class TaskStatus(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

@dataclass
class Crop:
    """Data model for crop information"""
    crop_type: CropType
    variety: str = ""
    planting_date: Optional[datetime] = None
    expected_harvest_date: Optional[datetime] = None
    growth_stage: str = "Planted"
    expected_yield: float = 0.0
    market_value: float = 0.0
    water_requirement: float = 0.0  # mm per season
    fertilizer_requirement: Dict[str, float] = field(default_factory=dict)  # NPK requirements
    pest_susceptibility: List[str] = field(default_factory=list)
    disease_susceptibility: List[str] = field(default_factory=list)
    optimal_temperature_range: tuple = (15.0, 30.0)  # (min, max) in Celsius
    optimal_ph_range: tuple = (6.0, 7.5)  # (min, max)
    
    def __post_init__(self):
        """Set default fertilizer requirements if not provided"""
        if not self.fertilizer_requirement:
            self.fertilizer_requirement = self._get_default_fertilizer_requirement()
    
    def _get_default_fertilizer_requirement(self) -> Dict[str, float]:
        """Get default fertilizer requirements based on crop type"""
        requirements = {
            CropType.WHEAT: {"N": 120, "P": 60, "K": 40},
            CropType.CORN: {"N": 180, "P": 80, "K": 60},
            CropType.RICE: {"N": 100, "P": 50, "K": 50},
            CropType.SOYBEANS: {"N": 60, "P": 45, "K": 60},
            CropType.TOMATOES: {"N": 150, "P": 100, "K": 200},
            CropType.POTATOES: {"N": 120, "P": 80, "K": 150},
            CropType.COTTON: {"N": 100, "P": 50, "K": 80}
        }
        return requirements.get(self.crop_type, {"N": 100, "P": 50, "K": 50})
    
    def get_days_to_harvest(self) -> Optional[int]:
        """Calculate days until expected harvest"""
        if self.expected_harvest_date:
            return (self.expected_harvest_date - datetime.now()).days
        return None
    
    def is_harvest_ready(self) -> bool:
        """Check if crop is ready for harvest"""
        days_to_harvest = self.get_days_to_harvest()
        return days_to_harvest is not None and days_to_harvest <= 0

@dataclass
class Field:
    """Data model for field information"""
    id: str
    name: str
    area: float  # hectares
    latitude: float
    longitude: float
    soil_type: SoilType
    irrigation_type: IrrigationType
    crop: Optional[Crop] = None
    soil_ph: float = 7.0
    organic_matter: float = 3.0
    drainage_quality: str = "Good"  # Poor, Fair, Good, Excellent
    slope: float = 0.0  # degrees
    last_soil_test_date: Optional[datetime] = None
    field_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def __post_init__(self):
        """Initialize field with default values"""
        if not self.field_history:
            self.field_history = []
    
    def add_crop(self, crop: Crop):
        """Add a crop to the field"""
        self.crop = crop
        self.field_history.append({
            'date': datetime.now().isoformat(),
            'action': 'crop_planted',
            'crop_type': crop.crop_type.value,
            'variety': crop.variety
        })
    
    def get_area_in_acres(self) -> float:
        """Convert area from hectares to acres"""
        return self.area * 2.47105
    
    def calculate_field_capacity(self) -> float:
        """Estimate field capacity based on soil type"""
        capacity_map = {
            SoilType.CLAY: 0.35,
            SoilType.LOAM: 0.25,
            SoilType.SANDY: 0.15,
            SoilType.SILT: 0.30,
            SoilType.ROCKY: 0.10
        }
        return capacity_map.get(self.soil_type, 0.25)
    
    def is_suitable_for_crop(self, crop_type: CropType) -> tuple[bool, List[str]]:
        """Check if field is suitable for a specific crop"""
        issues = []
        
        # Check pH compatibility
        crop = Crop(crop_type)
        min_ph, max_ph = crop.optimal_ph_range
        if self.soil_ph < min_ph or self.soil_ph > max_ph:
            issues.append(f"Soil pH ({self.soil_ph}) outside optimal range ({min_ph}-{max_ph})")
        
        # Check drainage for crops like rice
        if crop_type == CropType.RICE and self.drainage_quality in ["Good", "Excellent"]:
            issues.append("Rice requires poor drainage (flooded conditions)")
        
        # Check soil type compatibility
        unsuitable_combinations = [
            (CropType.RICE, [SoilType.SANDY, SoilType.ROCKY]),
            (CropType.POTATOES, [SoilType.CLAY]),
            (CropType.WHEAT, [SoilType.ROCKY])
        ]
        
        for crop_check, unsuitable_soils in unsuitable_combinations:
            if crop_type == crop_check and self.soil_type in unsuitable_soils:
                issues.append(f"{crop_type.value} not well suited for {self.soil_type.value} soil")
        
        return len(issues) == 0, issues

@dataclass
class Task:
    """Data model for agricultural tasks"""
    task_id: str
    task_name: str
    task_type: TaskType
    field_id: Optional[str] = None
    crop_type: Optional[CropType] = None
    priority: Priority = Priority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    due_date: Optional[datetime] = None
    estimated_hours: float = 1.0
    actual_hours: float = 0.0
    description: str = ""
    assigned_to: str = ""
    equipment_needed: List[str] = field(default_factory=list)
    materials_needed: List[Dict[str, Any]] = field(default_factory=list)
    weather_dependent: bool = False
    dependencies: List[str] = field(default_factory=list)  # Task IDs that must complete first
    created_date: datetime = field(default_factory=datetime.now)
    completed_date: Optional[datetime] = None
    notes: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_note(self, note: str, author: str = "System"):
        """Add a note to the task"""
        self.notes.append({
            'timestamp': datetime.now().isoformat(),
            'author': author,
            'note': note
        })
    
    def mark_completed(self, actual_hours: Optional[float] = None):
        """Mark task as completed"""
        self.status = TaskStatus.COMPLETED
        self.completed_date = datetime.now()
        if actual_hours is not None:
            self.actual_hours = actual_hours
        self.add_note("Task completed")
    
    def is_overdue(self) -> bool:
        """Check if task is overdue"""
        if self.due_date and self.status not in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            return datetime.now() > self.due_date
        return False
    
    def get_time_until_due(self) -> Optional[int]:
        """Get hours until task is due"""
        if self.due_date and self.status not in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            delta = self.due_date - datetime.now()
            return int(delta.total_seconds() / 3600)
        return None
    
    def calculate_priority_score(self) -> float:
        """Calculate numeric priority score for scheduling"""
        base_score = {
            Priority.CRITICAL: 1.0,
            Priority.HIGH: 2.0,
            Priority.MEDIUM: 3.0,
            Priority.LOW: 4.0
        }[self.priority]
        
        # Adjust score based on due date urgency
        time_until_due = self.get_time_until_due()
        if time_until_due is not None:
            if time_until_due <= 2:  # Within 2 hours
                base_score *= 0.5  # Higher priority
            elif time_until_due <= 24:  # Within 24 hours
                base_score *= 0.8
            elif time_until_due > 168:  # More than a week
                base_score *= 1.5  # Lower priority
        
        return base_score

@dataclass
class WeatherData:
    """Data model for weather information"""
    timestamp: datetime
    temperature: float  # Celsius
    humidity: float  # Percentage
    precipitation: float  # mm
    wind_speed: float  # km/h
    wind_direction: float  # degrees
    pressure: float  # hPa
    solar_radiation: float = 0.0  # W/m²
    uv_index: float = 0.0
    visibility: float = 10.0  # km
    
    def is_suitable_for_spraying(self) -> tuple[bool, List[str]]:
        """Check if weather conditions are suitable for pesticide application"""
        issues = []
        
        if self.wind_speed > 15:
            issues.append(f"Wind speed too high ({self.wind_speed:.1f} km/h > 15 km/h)")
        
        if self.humidity < 30:
            issues.append(f"Humidity too low ({self.humidity:.1f}% < 30%)")
        
        if self.precipitation > 0.1:
            issues.append(f"Rain present ({self.precipitation:.1f}mm)")
        
        if self.temperature < 5 or self.temperature > 35:
            issues.append(f"Temperature outside optimal range ({self.temperature:.1f}°C)")
        
        return len(issues) == 0, issues
    
    def calculate_growing_degree_days(self, base_temp: float = 10.0) -> float:
        """Calculate growing degree days"""
        return max(0, self.temperature - base_temp)
    
    def calculate_heat_stress_index(self, crop_type: CropType) -> float:
        """Calculate heat stress index for crops"""
        optimal_temps = {
            CropType.WHEAT: 20.0,
            CropType.CORN: 25.0,
            CropType.RICE: 28.0,
            CropType.SOYBEANS: 25.0,
            CropType.TOMATOES: 23.0,
            CropType.POTATOES: 18.0,
            CropType.COTTON: 28.0
        }
        
        optimal_temp = optimal_temps.get(crop_type, 22.0)
        temp_deviation = abs(self.temperature - optimal_temp)
        
        # Stress index from 0 (no stress) to 100 (extreme stress)
        stress_index = min(100, temp_deviation * 5)
        return stress_index

@dataclass
class SoilData:
    """Data model for soil information"""
    field_id: str
    sample_date: datetime
    depth: str  # e.g., "0-30cm"
    ph: float
    organic_matter: float  # percentage
    nitrogen: float  # ppm
    phosphorus: float  # ppm
    potassium: float  # ppm
    moisture: float  # percentage
    temperature: float  # Celsius
    electrical_conductivity: float = 0.0  # dS/m
    bulk_density: float = 1.3  # g/cm³
    texture_sand: float = 33.3  # percentage
    texture_silt: float = 33.3  # percentage
    texture_clay: float = 33.3  # percentage
    
    def __post_init__(self):
        """Validate soil texture percentages sum to 100"""
        total_texture = self.texture_sand + self.texture_silt + self.texture_clay
        if abs(total_texture - 100.0) > 1.0:  # Allow 1% tolerance
            # Normalize to 100%
            self.texture_sand = (self.texture_sand / total_texture) * 100
            self.texture_silt = (self.texture_silt / total_texture) * 100
            self.texture_clay = (self.texture_clay / total_texture) * 100
    
    def get_soil_texture_class(self) -> str:
        """Determine soil texture class based on sand, silt, clay percentages"""
        sand, silt, clay = self.texture_sand, self.texture_silt, self.texture_clay
        
        if clay >= 40:
            return "Clay"
        elif sand >= 85:
            return "Sand"
        elif silt >= 80:
            return "Silt"
        elif clay >= 35:
            if sand >= 45:
                return "Sandy Clay"
            else:
                return "Silty Clay"
        elif clay >= 27:
            if sand >= 20:
                return "Clay Loam"
            else:
                return "Silty Clay Loam"
        elif clay >= 20:
            if sand >= 45:
                return "Sandy Clay Loam"
            elif silt >= 27:
                return "Silt Loam"
            else:
                return "Loam"
        elif silt >= 50:
            if clay >= 12:
                return "Silt Loam"
            else:
                return "Silt"
        elif sand >= 70:
            if clay >= 15:
                return "Sandy Clay Loam"
            else:
                return "Sandy Loam"
        else:
            return "Loam"
    
    def calculate_cation_exchange_capacity(self) -> float:
        """Estimate CEC based on clay content and organic matter"""
        # Simple estimation: CEC ≈ clay% * 0.6 + OM% * 200
        cec = self.texture_clay * 0.6 + self.organic_matter * 200
        return round(cec, 1)
    
    def get_nutrient_status(self, nutrient: str) -> str:
        """Get nutrient status classification"""
        nutrient = nutrient.upper()
        
        thresholds = {
            'N': {'low': 20, 'medium': 40, 'high': 60},
            'P': {'low': 15, 'medium': 30, 'high': 50},
            'K': {'low': 100, 'medium': 200, 'high': 300}
        }
        
        if nutrient not in thresholds:
            return "Unknown"
        
        value = getattr(self, nutrient.lower(), 0)
        thresh = thresholds[nutrient]
        
        if value < thresh['low']:
            return "Low"
        elif value < thresh['medium']:
            return "Medium"
        elif value < thresh['high']:
            return "High"
        else:
            return "Very High"
    
    def is_suitable_moisture(self, crop_type: CropType) -> tuple[bool, str]:
        """Check if current moisture is suitable for crop"""
        optimal_ranges = {
            CropType.RICE: (80, 100),  # Flooded conditions
            CropType.WHEAT: (25, 35),
            CropType.CORN: (30, 40),
            CropType.SOYBEANS: (25, 35),
            CropType.TOMATOES: (30, 40),
            CropType.POTATOES: (25, 35),
            CropType.COTTON: (25, 35)
        }
        
        min_moisture, max_moisture = optimal_ranges.get(crop_type, (25, 40))
        
        if self.moisture < min_moisture:
            return False, f"Too dry ({self.moisture:.1f}% < {min_moisture}%)"
        elif self.moisture > max_moisture:
            return False, f"Too wet ({self.moisture:.1f}% > {max_moisture}%)"
        else:
            return True, f"Optimal moisture level ({self.moisture:.1f}%)"

# Utility functions for data validation and conversion

def validate_coordinates(latitude: float, longitude: float) -> bool:
    """Validate geographic coordinates"""
    return -90 <= latitude <= 90 and -180 <= longitude <= 180

def convert_temperature(temp: float, from_unit: str, to_unit: str) -> float:
    """Convert temperature between Celsius and Fahrenheit"""
    if from_unit.upper() == to_unit.upper():
        return temp
    
    if from_unit.upper() == 'C' and to_unit.upper() == 'F':
        return (temp * 9/5) + 32
    elif from_unit.upper() == 'F' and to_unit.upper() == 'C':
        return (temp - 32) * 5/9
    else:
        raise ValueError("Unsupported temperature units")

def convert_area(area: float, from_unit: str, to_unit: str) -> float:
    """Convert area between hectares and acres"""
    if from_unit.upper() == to_unit.upper():
        return area
    
    if from_unit.upper() == 'HA' and to_unit.upper() == 'ACRES':
        return area * 2.47105
    elif from_unit.upper() == 'ACRES' and to_unit.upper() == 'HA':
        return area / 2.47105
    else:
        raise ValueError("Unsupported area units")

def parse_npk_ratio(npk_string: str) -> Dict[str, float]:
    """Parse NPK ratio string (e.g., '10-10-10') into dictionary"""
    try:
        parts = npk_string.split('-')
        if len(parts) != 3:
            raise ValueError("NPK ratio must be in format 'N-P-K'")
        
        return {
            'N': float(parts[0]),
            'P': float(parts[1]),
            'K': float(parts[2])
        }
    except (ValueError, IndexError) as e:
        raise ValueError(f"Invalid NPK ratio format: {e}")

