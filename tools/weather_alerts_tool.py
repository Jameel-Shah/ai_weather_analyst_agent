import json # To conevrt into json 
from langchain.tools import tool # To create langchain tools
from weather_api import get_forcast_data # to get forcast data from API

@tool
def get_weather_alerts(city: str)-> str:
    '''Get  available official weather alerts for a city.'''

    try:
        # Get forcast data
        data= get_forcast_data(city)

        # Get Weather alerts
        alerts= data.get('alerts', {}).get('alert', [])

        # If there are no weather alerts
        if not alerts:
            return f'No weather alerts were returned for {city}.'

        result=[] # Empty list

        for alert in alerts:

            result.append({

                'headline': alert.get('headline'),
                'severity': alert.get('severity'),
                'event': alert.get('event'),
                'description': alert.get('desc'),
                'effective': alert.get('effective'),
                'expires': alert.get('expires'),
                'areas': alert.get('areas')
            })

        return json.dumps(result)

    except (RuntimeError, ValueError,  KeyError, TypeError) as e:
        return f'Could not retrive weather alerts: {e}'