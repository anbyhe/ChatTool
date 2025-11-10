import asyncio
import nest_asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client

nest_asyncio.apply()


async def main():
    async with sse_client("http://localhost:8050/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            print("Avaialbe Tools")
            for tool in tools_result.tools:
                print(f"Name is {tool.name}: {tool.description}")
            sumResult = await session.call_tool("add", arguments={"a": 2, "b": 3})
            print(f"2 + 3 is {sumResult.content[0].text}")

            mResult = await session.call_tool("multiply", arguments={"a": 2, "b": 3})
            print(f"2 * 3 is {mResult.content[0].text}")
if __name__ == "__main__":
    asyncio.run(main())
