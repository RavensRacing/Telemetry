from fastapi import FastAPI, Depends, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import models
import schemas
import sqlite3
import asyncio
from contextlib import asynccontextmanager
import json

DATABASE_URL = "sqlite:///./RavensRacing.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Start database polling when FastAPI starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(poll_database())  # Start the polling task
    yield  # Wait here until shutdown
    task.cancel()  # Cancel the task on shutdown
    try:
        await task  # Ensure it fully stops
    except asyncio.CancelledError:
        pass  # Ignore cancellation error

app = FastAPI(lifespan=lifespan)

clients = set()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Update if your frontend is on a different port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# Function to fetch the latest data from SQLite
def fetch_latest_data(last_id):
    conn = sqlite3.connect("RavensRacing.db")
    cursor = conn.cursor()

    # Query for new records (assuming `id` is an auto-increment primary key)
    cursor.execute("SELECT * FROM U_of_T_2024 WHERE id > ? ORDER BY id ASC", (last_id,))
    new_rows = cursor.fetchall()
    
    conn.close()
    
    return new_rows


# Background task to poll the database
async def poll_database():
    last_id = 0  # Track the last processed ID
    print("\n\nPolling started\n\n", clients, "\n\n")

    while True:
        new_data = fetch_latest_data(last_id)
        
        if new_data:
            last_id = new_data[-1][0]  # Update last ID with the latest entry
            for client in clients:
                for row in new_data:
                    await client.send_json(
                        {
                            "id": row[0],
                            "Time": row[1],
                            "GPS_Speed": row[2],
                            "GPS_Nsat": row[3],
                            "GPS_LatAcc": row[4],
                            "GPS_LonAcc": row[5],
                            "GPS_Slope": row[6],
                            "GPS_Heading": row[7],
                            "GPS_Gyro": row[8],
                            "GPS_Altitude": row[9],
                            "GPS_PosAccuracy": row[10],
                            "GPS_SpdAccuracy": row[11],
                            "GPS_Radius": row[12],
                            "GPS_Latitude": row[13],
                            "GPS_Longitude": row[14],
                            "FL_Shock": row[15],
                            "FR_Shock": row[16],
                            "BrakePressFront": row[17],
                            "BrakePressRear": row[18],
                            "Steering_AnglRaw": row[19],
                            "InlineAcc": row[20],
                            "LateralAcc": row[21],
                            "VerticalAcc": row[22],
                            "RollRate": row[23],
                            "YawRate": row[24],
                            "SteeringAngle": row[25],
                            "BRK_PRESS_F": row[26],
                            "BRK_PRESS_R": row[27],
                            "ECU_THROTTLE": row[28]
                        })  # Adjust fields based on your DB

        await asyncio.sleep(0.5)  # Poll every 0.5 seconds


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/telemetry/", response_model=schemas.TelemetryCreate)
def create_telemetry(entry: schemas.TelemetryCreate, db: Session = Depends(get_db)):
    new_entry = models.Telemetry(**entry.model_dump())
    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)
    return new_entry

@app.get("/telemetry/", response_model=list[schemas.TelemetryResponse])
def get_telemetry(db: Session = Depends(get_db)):
    return db.query(models.Telemetry).all()

# WebSocket endpoint
@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.add(websocket)

    try:
        while True:
            await asyncio.sleep(10)  # Keep the connection alive
    except Exception as e:
        print(f"Client disconnected: {e}")
    finally:
        clients.remove(websocket)
