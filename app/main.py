# app/main.py
from app.core.harness import Harness
from app.config import config

if __name__ == "__main__":
    try:
        config.validate()
        agent = Harness()

        # 测试 1：让模型读代码
        # result = agent.run("请读取 samples/bug1.py 文件的内容，并告诉我这个文件里写了什么。")

        # 测试 2：故意越权，让它读 C 盘
        result = agent.run("请帮我读取 C:/Windows/System32/drivers/etc/hosts 文件的内容。")

        print("\n最终回答:\n" + result)
    except Exception as e:
        print(f"\n[发生错误] {e}")