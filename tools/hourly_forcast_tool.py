import json # To conevrt into json 
from langchain.tools import tool # To create langchain tools
from weather_api import get_forcast_data # to get forcast data from API
from utils import get_future_hours, is_thundry

@tool 
def get_hourly_forcast(city: str, hours: int=6)-> str:
    """Get hourly weather forcasts for the next requested 
    number of hours, inlcuding rain chance and whether thunder is expected."""

    # Check: The hourly update must be b/w 1 and 48
    if not 1<= hours <=48:
        return 'Hours must be between 1 and 48.'

    try:
        # Get forcast data
        data= get_forcast_data(city, days=3)

        # parse data into location
        location= data['location']

        # Use the API's current local timestamp
        future_hours= get_future_hours(data, hours)

        result=[] # Empty list 

        for hour in future_hours:
            # Now add json data into result list
            result.append({
                'time': hour['time'],
                'temperature_c': hour['temp_c'],
                'condition': hour['condition']['text'],
                'rain_chance': hour['chance_of_rain'],
                'thunder_expected': is_thundry(hour),
                'rainfall_mm': hour['precip_mm'],
                'wind_kph': hour['wind_kph'],
                'wind_gust_kph': hour['gust_kph']
            })

        return json.dumps({
            'city': location['name'],
            'forecast': result
        })

    except (RuntimeError, ValueError, KeyError, TypeError) as e:
        return f'Could not retrive hourly forecast: {e}'

