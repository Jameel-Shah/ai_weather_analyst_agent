import json # To conevrt into json 
from langchain.tools import tool # To create langchain tools
from weather_api import get_current_data # to get cuurent data from API

@tool
def get_current_weather(city: str)-> str:
    """Get current weather attributes for a city."""

    try:
        data= get_current_data(city)

        # parse data into location & current 
        location= data['location']
        current= data['current']

        result={
            'city': location['name'],
            'country': location['country'],
            'temperature_c': current['temp_c'],
            'feels_like_c': current['feelslike_c'],
            'humidity': current['humidity'],
            'wind_speed_kph': current['wind_kph'],
            'wind_direction': current['wind_dir'],
            'pressure_mb': current['pressure_mb'],
            'uv_index': current['uv'],
            'last_updated': current['last_updated']
        }
        # Return results in json format
        return json.dumps(result)

    except(RuntimeError, ValueError,  KeyError, TypeError) as e:
        return f'Could not retrive current weather: {e}'