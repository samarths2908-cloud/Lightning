from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Location(BaseModel):
    latitude: float
    longitude: float
    address: Optional[str] = None

class WeatherData(BaseModel):
    temperature: float
    humidity: float
    precipitation: float
    clouds: float
    thunderstorm_probability: float
    wind_speed: float
    description: str

class LightningRisk(BaseModel):
    level: str  # "safe", "yellow", "red"
    message_en: str
    message_kn: str
    weather: WeatherData
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class FarmerLocation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    farmer_id: str
    location: Location
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AlertHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    farmer_id: str
    alert_level: str
    message_en: str
    message_kn: str
    location: Location
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# Mock Weather Data Generator
def generate_mock_weather(simulate_alert: Optional[str] = None):
    """Generate mock weather data with optional alert simulation"""
    
    if simulate_alert == "red":
        # Simulate high lightning risk
        return WeatherData(
            temperature=28.0 + random.uniform(-3, 3),
            humidity=85.0 + random.uniform(0, 10),
            precipitation=15.0 + random.uniform(5, 10),
            clouds=90.0 + random.uniform(0, 10),
            thunderstorm_probability=95.0,
            wind_speed=25.0 + random.uniform(5, 15),
            description="Severe Thunderstorm"
        )
    elif simulate_alert == "yellow":
        # Simulate medium lightning risk
        return WeatherData(
            temperature=30.0 + random.uniform(-2, 2),
            humidity=70.0 + random.uniform(0, 10),
            precipitation=8.0 + random.uniform(2, 5),
            clouds=70.0 + random.uniform(0, 15),
            thunderstorm_probability=60.0,
            wind_speed=15.0 + random.uniform(5, 10),
            description="Thunderstorm Possible"
        )
    else:
        # Random weather - mostly safe with occasional warnings
        rand_val = random.random()
        
        if rand_val < 0.7:  # 70% safe
            return WeatherData(
                temperature=32.0 + random.uniform(-5, 5),
                humidity=60.0 + random.uniform(-10, 20),
                precipitation=0.0,
                clouds=40.0 + random.uniform(-20, 30),
                thunderstorm_probability=10.0 + random.uniform(0, 15),
                wind_speed=8.0 + random.uniform(0, 7),
                description="Partly Cloudy"
            )
        elif rand_val < 0.9:  # 20% yellow alert
            return WeatherData(
                temperature=29.0 + random.uniform(-3, 3),
                humidity=70.0 + random.uniform(0, 15),
                precipitation=5.0 + random.uniform(0, 5),
                clouds=65.0 + random.uniform(0, 20),
                thunderstorm_probability=55.0 + random.uniform(0, 15),
                wind_speed=15.0 + random.uniform(0, 10),
                description="Cloudy with Rain"
            )
        else:  # 10% red alert
            return WeatherData(
                temperature=27.0 + random.uniform(-2, 2),
                humidity=88.0 + random.uniform(0, 10),
                precipitation=12.0 + random.uniform(3, 8),
                clouds=92.0 + random.uniform(0, 8),
                thunderstorm_probability=85.0 + random.uniform(5, 15),
                wind_speed=28.0 + random.uniform(5, 12),
                description="Thunderstorm"
            )

def calculate_lightning_risk(weather: WeatherData) -> LightningRisk:
    """Calculate lightning risk based on weather conditions"""
    
    # Risk calculation logic
    if weather.thunderstorm_probability >= 70 or (weather.thunderstorm_probability >= 60 and weather.clouds >= 80):
        return LightningRisk(
            level="red",
            message_en="High lightning risk detected. Stop farming and move to a safe shelter immediately.",
            message_kn="ಹೆಚ್ಚಿನ ವಿದ್ಯುತ್ ಅಪಾಯ ಪತ್ತೆಯಾಗಿದೆ. ಕೃಷಿ ಕೆಲಸ ನಿಲ್ಲಿಸಿ ಮತ್ತು ತಕ್ಷಣ ಸುರಕ್ಷಿತ ಆಶ್ರಯಕ್ಕೆ ತೆರಳಿ.",
            weather=weather
        )
    elif weather.thunderstorm_probability >= 45 or (weather.clouds >= 70 and weather.precipitation >= 5):
        return LightningRisk(
            level="yellow",
            message_en="Thunderstorm approaching. Stay alert and avoid open fields.",
            message_kn="ಗುಡುಗು ಸಹಿತ ಮಳೆ ಸಮೀಪಿಸುತ್ತಿದೆ. ಎಚ್ಚರದಿಂದಿರಿ ಮತ್ತು ತೆರೆದ ಹೊಲಗಳಿಂದ ದೂರವಿರಿ.",
            weather=weather
        )
    else:
        return LightningRisk(
            level="safe",
            message_en="Weather conditions are safe. You can continue farming.",
            message_kn="ಹವಾಮಾನ ಪರಿಸ್ಥಿತಿಗಳು ಸುರಕ್ಷಿತವಾಗಿವೆ. ನೀವು ಕೃಷಿ ಕೆಲಸವನ್ನು ಮುಂದುವರಿಸಬಹುದು.",
            weather=weather
        )

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Lightning Safe Farmer API", "version": "1.0"}

@api_router.post("/location/save")
async def save_location(farmer_id: str, location: Location):
    """Save farmer's field location"""
    farmer_loc = FarmerLocation(farmer_id=farmer_id, location=location)
    await db.farmer_locations.insert_one(farmer_loc.dict())
    return {"status": "success", "message": "Location saved successfully", "data": farmer_loc}

@api_router.get("/location/{farmer_id}")
async def get_location(farmer_id: str):
    """Get farmer's saved location"""
    location = await db.farmer_locations.find_one(
        {"farmer_id": farmer_id},
        sort=[("created_at", -1)]
    )
    if not location:
        raise HTTPException(status_code=404, detail="No location found for this farmer")
    return FarmerLocation(**location)

@api_router.get("/weather/check")
async def check_weather(latitude: float, longitude: float, simulate: Optional[str] = None):
    """Check weather and lightning risk for given location"""
    # Generate mock weather data
    weather = generate_mock_weather(simulate)
    
    # Calculate lightning risk
    risk = calculate_lightning_risk(weather)
    
    return risk

@api_router.post("/alerts/save")
async def save_alert(farmer_id: str, alert_level: str, message_en: str, message_kn: str, location: Location):
    """Save alert to history"""
    alert = AlertHistory(
        farmer_id=farmer_id,
        alert_level=alert_level,
        message_en=message_en,
        message_kn=message_kn,
        location=location
    )
    await db.alert_history.insert_one(alert.dict())
    return {"status": "success", "message": "Alert saved to history"}

@api_router.get("/alerts/history/{farmer_id}")
async def get_alert_history(farmer_id: str, limit: int = 20):
    """Get alert history for farmer"""
    alerts = await db.alert_history.find(
        {"farmer_id": farmer_id}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    return [AlertHistory(**alert) for alert in alerts]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
