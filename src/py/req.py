import requests
import json
import os
from typing import *
from geopy import Nominatim


def get_coordinates(geo:str) -> tuple[float, float] | None:
    geolocator = Nominatim(user_agent="weather-bot")
    location = geolocator.geocode(geo + ", Russia")
    if location:
        return location.latitude, location.longitude
    return None


class Weather:
    def __init__(self, url="https://api.open-meteo.com/v1/forecast"):
        self.url = url
    
    def set_(self, geo:str, current_weather=True):
        coords = get_coordinates(geo)

        if not coords:
            return {"status": 404, "details": "City not found error"}
        
        self.latitude, self.longitude = get_coordinates(geo)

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
            "time":str(data['current_weather']['time']),
            "temperature": str(data['current_weather']['temperature'])+str(data['current_weather_units']['temperature']),
            "windspeed": str(data['current_weather']['windspeed'])+str(data['current_weather_units']['windspeed'])
            }
        
        if FileJSON().add_to_file(new_data):
            return new_data
        else:
            return {"status": 500, "details": "Saving error"}


class FileJSON:
    def __init__(self, path="src/req.json"):
        self.path = path
        self.format = ".json"


    def add_to_file(self, data:dict) -> bool:
        os.makedirs(os.path.dirname(self.path), exist_ok=True) 
        try:
            if os.path.exists(self.path):
                with open(self.path, "r+", encoding="utf-8") as file:
                    json.dump(data, file, indent=2, ensure_ascii=False)

                return True
        except Exception: return False

    @staticmethod
    def get_city(path="src/reqUser.json") -> str:
        def_city = "Moscow"
        try:
            with open(path, "r+", encoding="utf-8") as f:
                data = json.load(f)
                city = data.get("city", def_city)
                return city
        except FileNotFoundError: return def_city

if __name__ == "__main__":
    city = FileJSON().get_city()
    result = Weather().set_(city)