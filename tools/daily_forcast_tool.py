import json # To conevrt into json 
from langchain.tools import tool # To create langchain tools
from weather_api import get_forcast_data # to get forcast data from API

@tool
def get_daily_forecast(city: str, days: int=3) -> str:
    '''Get daily weather forecasts including minimum
    and maximum temperatures, rain and wind.'''

    if not 1 <=days <=14:
        return 'Days must be between 1 and 14.'

    try:
        data= get_forcast_data(city)

        result=[]

        for item in data['forecast']['forecastday']:
            day= item['day']
            astro=item['astro']

            result.append({
                'date': item['date'],
                'max_temp_c': day['maxtemp_c'],
                'min_temp_c': day['mintemp_c'],
                'avg_temp_c': day['avgtemp_c'],
                'condition': day['condition']['text'],
                'rain_chance': day['daily_chance_of_rain'],
                'total_rain_mm': day['totalprecip_mm'],
                'max_wind_kph': day['maxwind_kph'],
                'sunrise': astro['sunrise'],
                'sunset': astro['sunset']
            })

        return json.dumps(result)
    except (RuntimeError, ValueError, KeyError, TypeError) as e:
        return f'Could not retrive daily forcast: {e}'

