# app/models/ollama.py
import json
from openai import OpenAI
from .base import BaseModel, Action
from app.config import config


class OllamaModel(BaseModel):
    def __init__(self):
        # Ollama 兼容 OpenAI 接口，api_key 随便填即可
        self.client = OpenAI(
            api_key="ollama",
            base_url=f"{config.ollama_base_url.rstrip('/')}/v1",
            timeout=config.timeout_seconds
        )
        self.model = config.ollama_model

    def chat(self, messages, tools=None) -> Action:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                temperature=0.0
            )
        except Exception as e:
            raise RuntimeError(f"本地 Ollama 模型调用失败: {str(e)}")

        message = response.choices[0].message

        if message.tool_calls:
            tool_call = message.tool_calls[0]
            # 手动构造干净的 assistant 消息，避免 SDK 带出 null 字段导致网关解析失败
            raw_msg = {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    } for tc in message.tool_calls
                ]
            }
            return Action(
                tool_name=tool_call.function.name,
                arguments=json.loads(tool_call.function.arguments),
                reasoning_summary="模型发起工具调用",
                tool_call_id=tool_call.id,
                raw_message=raw_msg  # 使用手动构造的干净字典
            )
        else:
            return Action(
                finish=True,
                final_result=message.content,
                raw_message={"role": "assistant", "content": message.content}
            )