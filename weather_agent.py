from deepagents import create_deep_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import ModelRetryMiddleware, ModelFallbackMiddleware

from prompts import SYSTEM_PROMPT, STORM_ANALYST_PROMPT, RAIN_ANALYST_PROMPT
from tools.current_weather_tool import get_current_weather
from tools.hourly_forcast_tool import get_hourly_forcast
from tools.daily_forcast_tool import get_daily_forecast
from tools.weather_alerts_tool import get_weather_alerts
from tools.comparison_tool import compare_weather
from tools.storm_risk_tool import assess_storm_risk
from tools.rain_predictor_tool import predict_rain
from tools.pdf_report_tool import save_analysis_pdf

# Sub Agent 1 
storm_analyst={
    'name': 'storm_analyst',
    'description': 'Assesses storm risk (gusts, thunder, heavy rain, alerts) for a city in the coming hours.',
    'system_prompt': STORM_ANALYST_PROMPT,
    'model': 'google_genai:gemini-3.5-flash-lite',
    'tools': [assess_storm_risk, get_hourly_forcast, get_weather_alerts]
}

# Sub Agent 2
rain_analyst={
    'name': 'rain_analyst',
    'description': 'Predicts whether, when and how much it will rain in a city in the coming hours.',
    'system_prompt': RAIN_ANALYST_PROMPT,
    'tools': [predict_rain, get_hourly_forcast],
    'model': 'google_genai:gemini-3.5-flash-lite',
}

# Now we call tools
tools= [
        get_current_weather,
        get_hourly_forcast,
        get_daily_forecast,
        get_weather_alerts,
        compare_weather,
        save_analysis_pdf

    ]

# Now we enable conversation memory
checkpointer= InMemorySaver()

# Creating  Deep agent
weather_agent= create_deep_agent(
    model='google_genai:gemini-3.5-flash',
    tools=tools,
    checkpointer=checkpointer,
    system_prompt=SYSTEM_PROMPT,
    subagents=[storm_analyst, rain_analyst],
    middleware=[
        ModelRetryMiddleware(max_retries=4, initial_delay=5, backoff_factor=2), # Retry same model with backoff
        ModelFallbackMiddleware('google_genai:gemini-3.5-flash-lite') # then switch model
    ]
)
