# app/core/harness.py
from app.config import config
from app.models.base import BaseModel
from app.models.deepseek import DeepSeekModel
from app.tools.registry import registry
from app.security.guard import guard  # 引入刚写的守卫
import app.tools.basic_tools
import app.tools.fs_tools  # 引入新加的文件工具
import app.tools.sandbox_tools  # 新增：引入沙箱工具


class Harness:
    def __init__(self):
        if config.model_provider == "deepseek":
            self.model: BaseModel = DeepSeekModel()
        else:
            raise NotImplementedError(f"暂不支持模型商: {config.model_provider}")

    def run(self, task: str):
        print(f"\n[Harness] 接收到任务: {task}")

        messages = [
            {"role": "system", "content": "你是一个智能代码助手。请使用工具来完成任务。"},
            {"role": "user", "content": task}
        ]

        for iteration in range(1, config.max_iterations + 1):
            print(f"\n--- 迭代第 {iteration} 轮 ---")

            tools_schema = registry.get_schemas()
            action = self.model.chat(messages, tools=tools_schema)

            if action.finish:
                print(f"[Harness] 任务完成。")
                return action.final_result

            if action.raw_message:
                messages.append(action.raw_message)

            print(f"[Harness] 准备执行工具: {action.tool_name}，参数: {action.arguments}")

            # 门禁检查！
            allowed, reason = guard.check_permission(action.tool_name, action.arguments)
            if not allowed:
                print(f"[Guard 拦截] {reason}")
                tool_result = f"Security Error: {reason}"
            else:
                tool_result = registry.execute(action.tool_name, action.arguments)
                # 截断打印长度，防止刷屏
                print(f"[Harness] 工具执行结果: {str(tool_result)[:100]}...")

            messages.append({
                "role": "tool",
                "tool_call_id": action.tool_call_id,
                "name": action.tool_name,
                "content": str(tool_result)
            })

        raise RuntimeError(f"达到最大迭代次数 ({config.max_iterations})，任务未完成。")