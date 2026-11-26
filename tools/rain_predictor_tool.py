import json
from langchain.tools import tool
from weather_api import get_forcast_data
from utils import get_future_hours

@tool
def predict_rain(city: str, hours: int=6) -> str:
    '''Predict rain for a city over the next N Hours (1-48): whether rain is
    likely, when it starts, peak intensity and total expected rainfall.'''

    if not 1<=hours <=48:
        return 'Hours must be between 1 and 48.'

    try:
        data= get_forcast_data(city, days=3)
        future= get_future_hours(data, hours)

        if not future:
            return 'No upcoming forecast hours available.'

        rainy= [h for h in future if h ['chance_of_rain']>=50 or h['precip_mm']>=0.5]
        total_mm= round(sum(h['precip_mm'] for h in future ), 1)
        peak= max(future, key=lambda h: (h['precip_mm'], h['chance_of_rain']))

        return json.dumps({
            'city': data['location']['name'],
            'country': data['location']['country'],
            'window_hours': len(future),
            'first_rain_time': rainy[0]['time'] if rainy else None,
            'rainy_hours': len(rainy),
            'rain_expected': bool(rainy),
            'total_rain_mm': total_mm,
            'peak_time': peak['time'],
            'peak_rain_mm': peak['precip_mm'],
            'peak_rain_chance': peak['chance_of_rain'],
            'note': 'Forecast-based estimate, not a guarantee.',
        })

    except (RuntimeError, TypeError, KeyError, ValueError) as e:
        return f'Could not predict rain: {e}'

    