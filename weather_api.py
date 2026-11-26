import requests # For HTTP requests

from config import WEATHER_API_KEY # Importing config module

BASE_URL= 'https://api.weatherapi.com/v1' # API URL


# Method to fetch data from API
def fetch_weather(endpoint, city, **extra_params):

    url= f'{BASE_URL}/{endpoint}.json'

    # Parameters
    params={
        'key': WEATHER_API_KEY,
        'q': city,
        **extra_params
    }

    try:
        # using get method to fetch api data
        response= requests.get(
            url, 
            params=params, 
            timeout=15
            )

        # Using 'raise_for_status' method to throw errors
        response.raise_for_status()
        # converting response into json format
        data= response.json()
        # Throw error
        if 'error' in data:
            raise ValueError(data['error']['message'])

        return data

    except requests.RequestException as e:
        raise RuntimeError(f'Weather API request failed: {e}') from e

# Method to get current weather data
def get_current_data(city):
    return fetch_weather(
        'current',
        city
    )

# Method to fetch forecast data
def get_forcast_data(city, days=3):
    return fetch_weather(
        'forecast',
          city,
          days=days,
          alerts='yes'
    )