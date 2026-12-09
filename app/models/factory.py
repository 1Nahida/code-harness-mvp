# app/models/factory.py
from app.config import config
from .base import BaseModel
from .deepseek import DeepSeekModel
from .ollama import OllamaModel


# 如果以后有 Qwen 的云端类，也可以在这里引入

def get_model() -> BaseModel:
    """模型工厂：根据配置返回对应的模型实例"""
    provider = config.model_provider.lower()

    if provider == "deepseek":
        print("[Factory] 正在初始化 DeepSeek 云端模型...")
        return DeepSeekModel()
    elif provider == "ollama":
        print(f"[Factory] 正在初始化 本地 Ollama 模型 ({config.ollama_model})...")
        return OllamaModel()
    else:
        raise ValueError(f"[Factory] 未知的模型商配置: {provider}")