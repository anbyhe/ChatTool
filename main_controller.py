import asyncio
import nest_asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client
from contextlib import AsyncExitStack
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
from typing import Any, List, Dict
import json
from llm_router import Router
from database.vector_store import VectorStore
from service.synthesizer import Synthesizer
from config.settings import get_settings
from langfuse.decorators import observe

nest_asyncio.apply()
load_dotenv()


class MainController:
    def __init__(self, modelName: str = "deepseek-chat"):
        self.session = None
        self.exit_stack = AsyncExitStack()
        self.settings = get_settings()
        self.openai_client = None
        self.modelName = modelName
        self._initialized = False
        self.openai_client = AsyncOpenAI(
            api_key=self.settings.deepseek.api_key, base_url=self.settings.deepseek.base_url)
        self.vector_store = VectorStore()
        self.mcp_server_url = os.getenv("MCP_SERVER_URL")

    @observe
    async def initalize(self):
        if (self._initialized):
            return

        try:
            print("initializing mcp client")
            await self.connectMCPviaStdIO()
            self.router = Router(self.openai_client, modelName=self.modelName)
            self._initialized = True
            print("mcp client initialized")
        except Exception as e:
            print(e)

    @observe
    async def connectMCPServer(self):

        sse_transport = await self.exit_stack.enter_async_context(sse_client(self.mcp_server_url))
        read, write = sse_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(read, write))
        await self.session.initialize()
        tools_result = await self.session.list_tools()
        print("Avaialbe Tools")
        for tool in tools_result.tools:
            print(f"Name is {tool.name}: {tool.description}")

    @observe
    async def connectMCPviaStdIO(self):
        # Define server parameters
        server_params = StdioServerParameters(
            command="python",  # The command to run your server
            args=["server.py"],  # Arguments to the command
        )

        # Connect to the server
        read_stream, write_stream = await self.exit_stack.enter_async_context(stdio_client(server_params))
        self.session = await self.exit_stack.enter_async_context(ClientSession(read_stream, write_stream))
        await self.session.initialize()
        print("intialized mcp client with stdio server")
        # List available tools
        tools_result = await self.session.list_tools()
        print("Available tools:")
        for tool in tools_result.tools:
            print(f"  - {tool.name}: {tool.description}")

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

    @observe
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

    @observe
    async def process(self, query: str):
        try:
            print("processing routing")
            routingTarget = await self.router.queryRouter(query)
            print(
                f"processing routing done {routingTarget['primary_approach'] }")
            if (routingTarget['primary_approach'] == 'tools_only'):
                response = await self.processUserQuery(query)
                print(f"\nResponse: {response}")
                return response
            elif (routingTarget['primary_approach'] == 'rag_only'):
                results = self.vector_store.search(query, limit=3)
                response = Synthesizer.generate_response(
                    question=query, context=results)
                print(f"\nSynthesizer Response: {response}")
                print(type(response))
                return response.model_dump_json()
            else:
                response = await self.queryLLM(query)
                print(f"\nResponse: {response}")
                return response
        except Exception as e:
            print(e)

    @observe
    async def queryLLM(self, query: str):

        completion = await self.openai_client.chat.completions.create(
            model=self.modelName,
            messages=[
                {"role": "system", "content": "you are a helpful assistant ."},
                {
                    "role": "user",
                    "content": query,
                },
            ],)
        response = completion.choices[0].message.content
        return response
