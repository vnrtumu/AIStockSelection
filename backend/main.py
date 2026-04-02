import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routers import dashboard

load_dotenv()

app = FastAPI(title="Trading Agent API")

# Setup CORS for Frontend React App
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Multi-Agent Trading System API"}

@app.get("/config")
def get_config():
    return {"dummy_api_key": os.getenv("DUMMY_API_KEY", "Not Set")}
