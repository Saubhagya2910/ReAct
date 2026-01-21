import os
from dotenv import load_dotenv

# Load the .env file
load_dotenv()  # loads .env from project root

class Config:
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

   