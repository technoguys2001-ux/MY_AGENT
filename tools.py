from datetime import datetime
import json
import requests

from Utilities.utilities import log
def get_time():
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)")

def get_weather(city):
    url=f"https://wttr.in/{city}?format=4"
    response=requests.get(url,timeout=10)
    response.raise_for_status() # Raise an exception for HTTP errors if something goes wrong
    return response.text

def get_city():
    url="https://ipinfo.io/json"
    response=requests.get(url,timeout=10)
    data=response.json()
    response.raise_for_status() 
    return data.get("city","Unknown city")

TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Returns the current date and time as formateted string",
            "parameters":{}
        }
    },
    # return data.get("city","region","country","Unknown location")
    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Returns the current weather for a given city or location or area where i live",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"The name of the city to get the weather for"
                    }
                },
                "required":["city"]
            },
        }
    },
    {
        "type":"function",
        "function":{
            "name":"get_user_city",
            "description":"Returns the user's current city based on their IP address",
            "parameters":{}
        }
    }
]

FUNCTION_MAP={
    "get_current_time":get_time,
    "get_city_weather":get_weather,
    "get_user_city":get_city,
}


def run_tool(tool_call):
    func_name=tool_call.function.name
    func_args={}
    try:
        func_args=json.loads(tool_call.function.arguments or "{}")
        log(f" {func_name} {func_args}")
        
        fn=FUNCTION_MAP[func_name]
        result=fn(**func_args)
    except Exception as e:
        result=f"Error occurred while calling the function{func_name} : {e}"

    log(f"      {result} \n")
    return result