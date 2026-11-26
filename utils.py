from datetime import datetime

def get_future_hours(data: dict, hours: int) -> list:
    '''Return the next `hours` forecast hours after the city's local time.'''

    TIME_FORMAT= '%Y-%m-%d %H:%M'

    local_now= datetime.strptime(data['location']['localtime'], TIME_FORMAT)
    future=[]

    for day in data['forecast']['forecastday']:
        for h in day['hour']:
            if datetime.strptime(h['time'], TIME_FORMAT) > local_now:
                future.append(h)

    return future[:hours]

THUNDER_CODES=[1087, 1273, 1276, 1279, 1282]

def is_thundry(hour: dict)-> bool:
    '''True if the hour's weather condition involves thunder.'''
    
    cond= hour.get('condition', {})
    return cond.get('code') in THUNDER_CODES or 'thunder' in cond.get('text', '').lower()