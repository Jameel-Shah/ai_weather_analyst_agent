import json # To conevrt into json 
from langchain.tools import tool # To create langchain tools
from weather_api import get_current_data # to get current data from API

@tool 
def compare_weather(city1: str, city2: str)-> str:
    '''Compare current weather attributes of two cities'''

    try:
        # Here we use 'get_current_data' twice to compare two cities
        data1= get_current_data(city1)
        data2= get_current_data(city2)

        # Extract cities data
        def extract(data):
            current= data['current']
            location= data['location']

            return {
                'city': location['name'],
                'country': location['country'],
                'temperature_c': current['temp_c'],
                'humidity': current['humidity'],
                'condition': current['condition']['text'],
                'wind_kph': current['wind_kph'],
                'rainfall_mm': current['precip_mm'],
                'uv_index': current['uv']
            }

        result={
            'city_1': extract(data1),
            'city_2': extract(data2)
        }

        return json.dumps(result)

    except(RuntimeError, ValueError, KeyError, TypeError) as e:
        return f'Could not compare weather: {e}'
