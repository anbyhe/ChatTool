import os
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
import json

load_dotenv()
testkey = os.getenv("OPENAI_API_KEY")
modelName = "deepseek-chat"

client = OpenAI(api_key=testkey, base_url="https://api.deepseek.com")


class CalendarEvent(BaseModel):
    event: str
    date: str
    participants: list[str]


completion = client.chat.completions.parse(
    model=modelName,
    messages=[
        {"role": "system", "content": "extract event info and return json format."},
        {
            "role": "user",
            "content": "John and Jason will goto play badminton on Sunday.",
        },
    ],
    response_format={'type': 'json_object'}
)

if completion.choices[0].message.content:
    data = json.loads(completion.choices[0].message.content)
    event = CalendarEvent(**data)
    print(f" {event.event}, {event.date} and {event.participants}")
