# app/models/deepseek.py
import json
import urllib.request
from .base import BaseModel, Action
from app.config import config


class DeepSeekModel(BaseModel):
    def __init__(self):
        self.api_key = config.deepseek_api_key
        self.base_url = config.deepseek_base_url
        self.model = config.deepseek_model

    def chat(self, messages, tools=None) -> Action:
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.0
        }
        if tools:
            payload["tools"] = tools

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=config.timeout_seconds) as response:
                res_data = json.loads(response.read().decode("utf-8"))
        except Exception as e:
            raise RuntimeError(f"模型 API 调用失败: {str(e)}")

        choice = res_data.get("choices", [{}])[0]
        message = choice.get("message", {})
        tool_calls = message.get("tool_calls")

        if tool_calls:
            func = tool_calls[0].get("function", {})
            return Action(
                tool_name=func.get("name"),
                arguments=json.loads(func.get("arguments", "{}")),
                reasoning_summary="模型发起工具调用",
                tool_call_id=tool_calls[0].get("id"),
                raw_message=message
            )
        else:
            return Action(
                finish=True,
                final_result=message.get("content", ""),
                raw_message=message
            )