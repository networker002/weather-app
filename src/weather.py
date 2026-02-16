import requests
import json
import os
from typing import *
from geopy import Nominatim
from datetime import datetime


def get_coordinates(geo: str) -> tuple[float, float] | None:
    geolocator = Nominatim(user_agent="weather-bot")
    location = geolocator.geocode(geo + ", Russia")
    if location:
        return location.latitude, location.longitude
    return None


class Weather:
    def __init__(self, url="https://api.open-meteo.com/v1/forecast"):
        self.url = url
        self.latitude = None
        self.longitude = None
    

    def set_(self, geo: str, current_weather=True):
        coords = get_coordinates(geo)
        if not coords:
            return {"status": 404, "details": f"City '{geo}' not found"}
        
        self.latitude, self.longitude = coords

        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "current_weather": current_weather,
            "timezone": "Europe/Moscow"
        }

        req = requests.get(self.url, params=params)
        data = req.json()

        if 'current_weather' not in data:
            return {"status": 500, "details": "API error"}

        new_data = {
            "geo": geo,
            "time": data['current_weather']['time'],
            "temperature": f"{data['current_weather']['temperature']}{data['current_weather_units']['temperature']}",
            "windspeed": f"{data['current_weather']['windspeed']}{data['current_weather_units']['windspeed']}",
            "timestamp": datetime.now().isoformat()
        }
        
        if FileJSON().add_to_file(new_data):
            return new_data
        else:
            return {"status": 500, "details": "Saving error"}


class FileJSON:
    def __init__(self, path="data/weather.json"):
        self.path = path


    def add_to_file(self, data: dict) -> bool:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as file:
                    existing_data = json.load(file)
                    if isinstance(existing_data, list):
                        existing_data.append(data)
                    else:
                        existing_data = [data]
            else:
                existing_data = [data]
            
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump(existing_data, file, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"File error: {e}")
            return False


    @staticmethod
    def get_city(config_path="config/config.json") -> str:

        city = os.getenv('CITY')
        if city:
            print(f"Using CITY from env: {city}")
            return city
        
        def_city = "Moscow"
        try:
            if os.path.exists(config_path):
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    city = data.get("city", def_city)
                    print(f"Using city from config: {city}")
                    return city
        except Exception as e:
            print(f"Config error: {e}")
        print(f"Using default city: {def_city}")
        return def_city


def main():
    city = FileJSON.get_city()
    result = Weather().set_(city)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
