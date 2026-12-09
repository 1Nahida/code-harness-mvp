# app/main.py
from app.core.harness import Harness
from app.config import config

if __name__ == "__main__":
    try:
        config.validate() # 检查环境变量
        agent = Harness()
        result = agent.run("现在几点了？请告诉我准确的时间。")
        print("\n最终回答:\n" + result)
    except Exception as e:
        print(f"\n[发生错误] {e}")