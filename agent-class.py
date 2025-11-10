import asyncio
import nest_asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from contextlib import AsyncExitStack
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
from typing import Any, List, Dict
import json

nest_asyncio.apply()

load_dotenv()


class MCPClient:
    def __init__(self, modelName: str = "deepseek-chat"):
        self.session = None
        self.exit_stack = AsyncExitStack()
        self.openai_client = None
        self.modelName = modelName
        self.async_setup()

    async def async_setup(self):
        await self.connectMCPServer()

    async def connectMCPServer(self):

        sse_transport = await self.exit_stack.enter_async_context(sse_client(("http://localhost:8052/sse")))
        read, write = sse_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(read, write))
        await self.session.initialize()
        tools_result = await self.session.list_tools()
        print("Avaialbe Tools")
        for tool in tools_result.tools:
            print(f"Name is {tool.name}: {tool.description}")

    async def get_mcp_tools(self) -> List[Dict[str, Any]]:
        """Get available tools from the MCP server in OpenAI format.

        Returns:
            A list of tools in OpenAI format.
        """

        tools_result = await self.session.list_tools()
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,
                },
            }
            for tool in tools_result.tools
        ]

    async def processUserQuery(self, query: str) -> str:
        """Process a query using OpenAI and available MCP tools.

        Args:
            query: The user query.

        Returns:
            The response from OpenAI.
        """
        tools = await self.get_mcp_tools()

        print(tools)

        response = await self.openai_client.chat.completions.create(
            model=self.modelName,
            messages=[{"role": "user", "content": query}],
            tools=tools,
            tool_choice="auto")

        assistant_message = response.choices[0].message

        print(f"debug assistant_message {assistant_message}")

        # Initialize conversation with user query and assistant response
        messages = [
            {"role": "user", "content": query},
            assistant_message,
        ]

        # Handle tool calls if present
        if assistant_message.tool_calls:
            # Process each tool call
            for tool_call in assistant_message.tool_calls:
                # Execute tool call
                result = await self.session.call_tool(
                    tool_call.function.name,
                    arguments=json.loads(tool_call.function.arguments),
                )

                # Add tool response to conversation
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result.content[0].text,
                    }
                )

            # Get final response from OpenAI with tool results
            final_response = await self.openai_client.chat.completions.create(
                model=self.modelName,
                messages=messages,
                tools=tools,
                tool_choice="none",  # Don't allow more tool calls
            )

            return final_response.choices[0].message.content

        # No tool calls, just return the direct response
        return assistant_message.content

    async def cleanup(self):
        """Clean up resources."""
        await self.exit_stack.aclose()

    async def process(self, query: str):

        self.openai_client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"), base_url="https://api.deepseek.com")
        await self.connectMCPServer()
        # query = "What's the weather like in Shanghai(latitdue 31.2304, longitude 121.4737) China today?"

        response = await self.processUserQuery(query)
        print(f"\nResponse: {response}")

        # query2 = "what is the value for 3 muliptly with 5 ?"

        # response2 = await processUserQuery(query2)
        # print(f"\nResponse: {response2}")

        await self.cleanup()

        return response


if __name__ == "__main__":
    query = "What's the weather like in Shanghai(latitdue 31.2304, longitude 121.4737) China today?"
    mcpClient = MCPClient()
    asyncio.run(mcpClient.process(query))
