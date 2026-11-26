import json
from langchain.tools import tool
from weather_api import get_forcast_data
from utils import get_future_hours, is_thundry

def _score_hour(h: dict) -> tuple[int, list[str]]:
    '''Score on forcast hour. Thresholds are starting points; tune them.'''
    score, factors= 0, []

    gust= h['gust_kph']

    if gust >=90:
        score += 3; factors.append(f'damaging gusts ({gust} kph)')
    elif gust>=60:
        score +=2; factors.append(f'strong gusts ({gust} kph)')
    elif gust>=40:
        score+=1; factors.append(f'gusty ({gust} kph)')

    if is_thundry(h):
        score += 3; factors.append(f'thunderstorm forecast ({h['condtion']['text']})')

    rain_mm= h['precip_mm']
    if rain_mm>=10:
        score +=3; factors.append(f'heavy rain ({rain_mm}mm/h)')
    elif rain_mm>=4:
        score +=2; factors.append(f'moderate rain ({rain_mm}mm/h)')

    if h['chance_of_rain']>=80 and rain_mm>=1:
        score += 1

    return score, factors

@tool
def assess_storm_risk(city: str, hours:int=24)-> str:
    '''Assess storm risk for a city over the next N hours (1-48) using
    gusts, thunder chance, rainfall and official alerts. Return a risk
    level (low/moderate/high), peak time and contributing factors.'''

    if not 1<=hours <=48:
        return 'Hours must be between 1 and 48.'

    try:
        data= get_forcast_data(city, days=3)
        future= get_future_hours(data, hours)

        if not future:
            return 'No upcoming forecast hours available.'

        scored= [(h, * _score_hour(h)) for h in future]
        peak_hour, peak_score, peak_factors= max(scored, key= lambda x:x[1])

        alerts= data.get('alerts', {}).get('alert', [])
        alert_events= [a.get('event') or a.get('headline') for a in alerts]

        level = 'high' if peak_score>=6 else 'moderate' if peak_score>=3 else 'low'
        if alerts and level == 'low':
            level= 'moderate' 

        return json.dumps({
            'city': data['location']['name'],
            'country': data['location']['country'],
            'window_hours': len(future),
            'risk_level': level,
            'peak_score': peak_score,
            'peak_time': peak_hour['time'],
            'key_factors': peak_factors,
            'official_alerts': alert_events,
            'note': 'Rule-based estimate from forecast data, not an official warning.'
        })

    except (KeyError, ValueError, TypeError, RuntimeError) as e:
        return f'Could not assess storm risk: {e}'
    