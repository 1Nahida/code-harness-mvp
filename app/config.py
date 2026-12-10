# app/config.py
import os
from dotenv import load_dotenv

# 自动加载根目录下的 .env 文件（如果没有该文件也不会报错）
load_dotenv()


class Config:
    def __init__(self):
        self.model_provider = os.getenv("MODEL_PROVIDER", "deepseek").lower()

        # DeepSeek 配置
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.deepseek_base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.deepseek_model = "deepseek-flash"

        # DashScope Qwen 配置
        self.qwen_api_key = os.getenv("QWEN_API_KEY", "")
        self.qwen_base_url = os.getenv("QWEN_BASE_URL", "")
        self.qwen_model = "qwen4-max"

        # Ollama 本地配置
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "qwen3.5:9b")

        # Harness 运行控制参数
        self.max_iterations = int(os.getenv("MAX_ITERATIONS", "8"))
        self.timeout_seconds = int(os.getenv("TIMEOUT_SECONDS", "120"))

    def validate(self):
        if self.model_provider == "deepseek" and not self.deepseek_api_key:
            raise ValueError("错误: 使用 DeepSeek 但未设置 DEEPSEEK_API_KEY 环境变量。")
        if self.model_provider == "qwen" and not self.qwen_api_key:
            raise ValueError("错误: 使用 Qwen 但未设置 QWEN_API_KEY 环境变量。")
        return True


config = Config()