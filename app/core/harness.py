# app/core/harness.py
from app.config import config
from app.models.base import BaseModel
from app.models.deepseek import DeepSeekModel
from app.tools.registry import registry
import app.tools.basic_tools  # 确保工具被注册


class Harness:
    def __init__(self):
        # 根据配置选择模型（目前先实现 DeepSeek）
        if config.model_provider == "deepseek":
            self.model: BaseModel = DeepSeekModel()
        else:
            raise NotImplementedError(f"暂不支持模型商: {config.model_provider}")

    def run(self, task: str):
        print(f"\n[Harness] 接收到任务: {task}")

        # 初始化上下文记忆
        messages = [
            {"role": "system", "content": "你是一个智能代码助手。请使用工具来完成任务。"},
            {"role": "user", "content": task}
        ]

        # 进入 ReAct 主循环
        for iteration in range(1, config.max_iterations + 1):
            print(f"\n--- 迭代第 {iteration} 轮 ---")

            # 1. 调用模型，带上可用工具的 Schema
            tools_schema = registry.get_schemas()
            action = self.model.chat(messages, tools=tools_schema)

            # 2. 如果模型决定结束，直接返回
            if action.finish:
                print(f"[Harness] 任务完成。")
                return action.final_result

            # 3. 记录模型的工具调用意图（原生协议需要记录 assistant 的 tool_calls）
            if action.raw_message:
                messages.append(action.raw_message)

            # 4. 执行工具（注意：这里需要加 Guard 门禁，后续实现，现在直接执行）
            print(f"[Harness] 准备执行工具: {action.tool_name}，参数: {action.arguments}")
            tool_result = registry.execute(action.tool_name, action.arguments)
            print(f"[Harness] 工具执行结果: {tool_result}")

            # 5. 将工具结果回填给模型
            messages.append({
                "role": "tool",
                "tool_call_id": action.tool_call_id,
                "name": action.tool_name,
                "content": tool_result
            })

        raise RuntimeError(f"达到最大迭代次数 ({config.max_iterations})，任务未完成。")