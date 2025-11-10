import os
from openai import OpenAI
from dotenv import load_dotenv
import json
load_dotenv()
testkey = os.getenv("OPENAI_API_KEY")
modelName = "deepseek-chat"

client = OpenAI(api_key=testkey, base_url="https://api.deepseek.com")

system_prompt = """
        please help to analyze the query and return a json：
        Please return ONLY valid JSON without any additional text, markdown, or code blocks.：
        {{
            "query_type": "factual|procedural|analytical|creative|conversational",
            "primary_approach": "rag_only|tools_only|rag_then_tools|tools_then_rag|direct_llm|parallel",
            "confidence": 0.0-1.0,
            "reasoning": "分析理由",
            "suggested_tools": ["tool1", "tool2"],
            "needs_context": true/false
        }}

        查询类型说明：
        - factual: 事实性问题，需要具体数据或文档
        - procedural: 流程操作问题，需要工具执行
        - analytical: 分析性问题，需要推理和计算
        - creative: 创造性问题，需要LLM生成内容
        - conversational: 对话性问题，需要上下文理解

        策略说明：
        - rag_only: 仅使用知识库
        - tools_only: 仅使用工具  
        - rag_then_tools: 先知识库后工具
        - tools_then_rag: 先工具后知识库
        - direct_llm: 直接由LLM处理
        - parallel: 并行处理
        """
query = "What's the weather like in Shanghai(latitdue 31.2304, longitude 121.4737) China today?"
completion = client.chat.completions.create(
    model=modelName,
    messages=[
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": query,
        },
    ],
)


response = completion.choices[0].message.content
print(response)
json_obj = json.loads(response.replace(
    '```json', '').replace('```', '').strip())
print(json_obj)
