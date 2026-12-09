# app/main.py
from app.core.harness import Harness
from app.config import config

if __name__ == "__main__":
    try:
        config.validate()
        agent = Harness()

        task = """
        1. 读取 samples/bug1.py 文件。
        2. 找出其中的 Bug 并修复。
        3. 把修复后的完整代码写到 sandbox/fixed.py 中。
        4. 运行 sandbox/fixed.py 验证修复是否成功。
        """
        result = agent.run(task)
        print("\n最终回答:\n" + result)
    except Exception as e:
        print(f"\n[发生错误] {e}")