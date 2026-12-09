# app/config.py
import os


class Config:
    def __init__(self):
        # 1. 运行模式：默认云端，可选 local
        self.model_provider = os.getenv("MODEL_PROVIDER", "deepseek").lower()

        # 2. DeepSeek 配置
        self.deepseek_api_key = os.getenv("DEEPSEEK_API_KEY", "")
        # 容错：如果没有配置 Base URL，默认用官方地址
        self.deepseek_base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.deepseek_model = "deepseek-chat"

        # 3. DashScope Qwen 配置
        self.qwen_api_key = os.getenv("QWEN_API_KEY", "")
        self.qwen_base_url = os.getenv("QWEN_BASE_URL", "")  # 必须手动配
        self.qwen_model = "qwen-max"

        # 4. Ollama 本地配置
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
        # 根据我们刚才的盘点，实际模型名是全小写的
        self.ollama_model = "qwen3.5:9b"

        # 5. Harness 运行控制参数
        self.max_iterations = int(os.getenv("MAX_ITERATIONS", "5"))  # 最大迭代次数
        self.timeout_seconds = int(os.getenv("TIMEOUT_SECONDS", "120"))  # 任务超时时间

    def validate(self):
        """在启动主循环前检查必要的配置"""
        if self.model_provider == "deepseek" and not self.deepseek_api_key:
            raise ValueError("错误: 使用 DeepSeek 但未设置 DEEPSEEK_API_KEY 环境变量。")
        if self.model_provider == "qwen" and not self.qwen_api_key:
            raise ValueError("错误: 使用 Qwen 但未设置 QWEN_API_KEY 环境变量。")
        return True


# 单例模式，全局共享
config = Config()