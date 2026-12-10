# app/models/deepseek.py
import json
from openai import OpenAI
from .base import BaseModel, Action
from app.config import config


class DeepSeekModel(BaseModel):
    def __init__(self):
        # 使用官方 SDK 初始化客户端
        self.client = OpenAI(
            api_key=config.deepseek_api_key,
            base_url=config.deepseek_base_url,
            timeout=config.timeout_seconds
        )
        self.model = config.deepseek_model

    def chat(self, messages, tools=None) -> Action:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                temperature=0.0
            )
        except Exception as e:
            raise RuntimeError(f"模型 API 调用失败: {str(e)}")

        message = response.choices[0].message

        # 1. 提取深度思考内容（兼容属性缺失的情况）
        reasoning = getattr(message, "reasoning_content", None)
        if reasoning is None and hasattr(message, "model_extra") and message.model_extra:
            reasoning = message.model_extra.get("reasoning_content")

        # 2. 判断是否有工具调用
        if message.tool_calls:
            tool_call = message.tool_calls[0]

            # 手动构造干净的 assistant 消息，只保留当前执行的这一个 tool_call
            raw_msg = {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        }
                    }
                ]
            }

            # 如果有思考过程，必须原样带回
            if reasoning:
                raw_msg["reasoning_content"] = reasoning

            return Action(
                tool_name=tool_call.function.name,
                arguments=json.loads(tool_call.function.arguments),
                reasoning_summary="模型发起工具调用",
                tool_call_id=tool_call.id,
                raw_message=raw_msg
            )

        else:
            # 纯文本回复，任务结束
            raw_msg = {"role": "assistant", "content": message.content}
            if reasoning:
                raw_msg["reasoning_content"] = reasoning

            return Action(
                finish=True,
                final_result=message.content,
                raw_message=raw_msg
            )