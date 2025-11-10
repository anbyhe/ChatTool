import os
from openai import OpenAI
from dotenv import load_dotenv
import requests
import json

load_dotenv()
testkey = os.getenv("OPENAI_API_KEY")
modelName = "deepseek-chat"

client = OpenAI(api_key=testkey, base_url="https://api.deepseek.com")


def searchKB(question: str):
    """
    load knowledge based from external or local file
    """
    with open("kb.json", "r") as f:
        return json.load(f)


tools = [
    {
        "type": "function",
        "function": {
            "name": "searchKB",
            "description": "Get the answer to the user's question from the knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                },
                "required": ["question"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    }
]

messages = [
    {"role": "system", "content": "You are a helpful assistant that answers questions from the knowledge base about our e-commerce store."},
    {
        "role": "user",
        "content": "What is the return policy?",
    },]

completion = client.chat.completions.create(
    model=modelName,
    messages=messages,
    tools=tools
)

completion.model_dump()


def call_function(name, args):
    if name == "searchKB":
        return searchKB(**args)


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
