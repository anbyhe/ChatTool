
from openai import AsyncOpenAI
import os
import asyncio
import nest_asyncio
from dotenv import load_dotenv
import json
from langfuse.decorators import observe
nest_asyncio.apply()

load_dotenv()


class Router:
    def __init__(self, llm,  modelName: str = "deepseek-chat"):

        self.llm = llm
        self.modelName = modelName
        self.system_prompt = """
        please help to analyze the query and return a json：
        Please return ONLY valid JSON without any additional text, markdown, or code blocks.：
        {{
            "query_type": "factual|procedural|analytical|creative|conversational",
            "primary_approach": "rag_only|tools_only|rag_then_tools|tools_then_rag|direct_llm|parallel",
            "confidence": 0.0-1.0,
            "reasoning": "reason why",
            "suggested_tools": ["tool1", "tool2"],
            "needs_context": true/false
        }}

        query_type details：
        - factual: related e-commerce question which we have base knowledge in our e-commerce store
        - procedural: Tools related question which we currently have weather, calculate tools in MCP server
        - analytical: analytical question required LLM to answer
        - creative: need LLM to answer
        - conversational: conversation realted and need context

        策略说明：
        - rag_only: only use rag that for e-commerce question
        - tools_only: only use tools for weather, sum and muliply calculation  
        - rag_then_tools: use rag then tools
        - tools_then_rag: use tool first then rag
        - direct_llm: direct call llm
        - parallel: parallel process
        """

    @observe
    async def queryRouter(self, query: str) -> dict:
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": query},
            ]
            completion = await self.llm.chat.completions.create(
                model=self.modelName,
                messages=messages,
            )
            response = completion.choices[0].message.content
            print(response)
            json_obj = json.loads(response.replace(
                '```json', '').replace('```', '').strip())
            print(json_obj)
            return json_obj
        except Exception as e:
            print(e)
