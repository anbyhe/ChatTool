from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
import requests

mcp = FastMCP(
    name='Calculator',
    host="0.0.0.0",
    port="8052",
    stateless_http=True
)


@mcp.tool()
def add(a: int, b: int) -> int:
    """ return the sum of two integral"""
    return a + b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    "return the multiply value of two integral"
    return a * b


@mcp.tool()
def get_weather(latitude, longitude):
    """This is a publically available API that returns the weather for a given location latitude and longitude."""
    response = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    data = response.json()
    print(f"get data {data} for location {latitude} and {longitude}")
    return data["current"]


if __name__ == "__main__":
    transport = "stdio"
    if transport == "sse":
        print("start mcp server with SSE")
        mcp.run(transport="sse")
    if transport == "stdio":
        print("start mcp server with stdio")
        mcp.run(transport="stdio")
    else:
        raise ValueError(f"start mcp server with SSE { transport}")
