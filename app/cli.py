# app/cli.py
import argparse
from app.core.harness import Harness
from app.config import config


def main():
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description="Code-Harness-MVP: 智能代码审查与修复 Agent")
    parser.add_argument("task", type=str, help="告诉 Agent 你想让它做什么")

    # 解析终端输入的参数
    args = parser.parse_args()

    try:
        # 校验环境变量
        config.validate()

        # 启动 Harness
        agent = Harness()
        result = agent.run(args.task)

        # 打印最终结果
        print("\n" + "=" * 50)
        print("✨ 最终回答:\n" + str(result))
        print("=" * 50 + "\n")
    except Exception as e:
        print(f"\n[发生错误] {e}")


if __name__ == "__main__":
    main()