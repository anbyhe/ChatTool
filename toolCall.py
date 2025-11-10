import os
from openai import OpenAI
from dotenv import load_dotenv
import requests
import json

load_dotenv()
testkey = os.getenv("OPENAI_API_KEY")
modelName = "deepseek-chat"

client = OpenAI(api_key=testkey, base_url="https://api.deepseek.com")


def get_weather(latitude, longitude):
    """This is a publically available API that returns the weather for a given location."""
    response = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    data = response.json()
    return data["current"]


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current temperature for provided coordinates in celsius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"},
                },
                "required": ["latitude", "longitude"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    }
]

messages = [
    {"role": "system", "content": "You are a helpful weather assistant. please get provided location latitude and longitude then continue"},
    {
        "role": "user",
        "content": "What's the weather like in Shanghai(latitdue 31.2304, longitude 121.4737) China today?",
    },]

completion = client.chat.completions.create(
    model=modelName,
    messages=messages,
    tools=tools
)

completion.model_dump()


def call_function(name, args):
    if name == "get_weather":
        return get_weather(**args)


for tool_call in completion.choices[0].message.tool_calls:
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)
    messages.append(completion.choices[0].message)

    result = call_function(name, args)
    messages.append(
        {"role": "tool", "tool_call_id": tool_call.id,
            "content": json.dumps(result)}
    )

completion2 = client.chat.completions.create(
    model=modelName,
    messages=messages,
    tools=tools
)

response = completion2.choices[0].message.content
print(response)
