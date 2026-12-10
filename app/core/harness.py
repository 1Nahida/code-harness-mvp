# app/core/harness.py
import os
import json
import uuid
from datetime import datetime
from app.config import config
from app.models.base import BaseModel
from app.models.factory import get_model
from app.tools.registry import registry
from app.security.guard import guard
from app.core.memory import MemoryManager

import app.tools.basic_tools
import app.tools.fs_tools
import app.tools.sandbox_tools


class Harness:
    def __init__(self):
        self.model: BaseModel = get_model()

        # 设定日志保存目录
        self.log_dir = os.path.join(guard.workspace, "logs")
        os.makedirs(self.log_dir, exist_ok=True)

    def run(self, task: str):
        task_id = str(uuid.uuid4())[:8]
        print(f"\n[Harness] 接收到任务 (Task ID: {task_id}): {task}")

        trace_logs = [{
            "timestamp": datetime.now().isoformat(),
            "event": "task_start",
            "task": task
        }]

        # 1. 初始化记忆管理器
        system_prompt = "你是一个智能代码助手。请使用工具来完成任务。当所有测试和检查都通过后，请立即输出最终答案，不要进行多余的操作。"
        memory = MemoryManager(system_prompt=system_prompt, max_turns=3)

        # 2. 加入用户的初始任务
        memory.add_user_message(task)

        try:
            for iteration in range(1, config.max_iterations + 1):
                print(f"\n--- 迭代第 {iteration} 轮 ---")

                tools_schema = registry.get_schemas()
                # 3. 获取裁剪后的上下文
                action = self.model.chat(memory.get_messages(), tools=tools_schema)

                trace_logs.append({
                    "iteration": iteration,
                    "event": "model_response",
                    "action": {
                        "tool_name": action.tool_name,
                        "arguments": action.arguments,
                        "finish": action.finish
                    }
                })

                if action.finish:
                    print(f"[Harness] 任务完成。")
                    trace_logs.append({"iteration": iteration, "event": "task_finish", "result": action.final_result})
                    return action.final_result

                # 4. 添加模型的助手消息（包含 tool_calls）
                if action.raw_message:
                    memory.add_message(action.raw_message)

                print(f"[Harness] 准备执行工具: {action.tool_name}，参数: {action.arguments}")

                allowed, reason = guard.check_permission(action.tool_name, action.arguments)
                if not allowed:
                    print(f"[Guard 拦截] {reason}")
                    tool_result = f"Security Error: {reason}"
                    trace_logs.append({
                        "iteration": iteration, "event": "guard_block", "reason": reason
                    })
                else:
                    tool_result = registry.execute(action.tool_name, action.arguments)
                    print(f"[Harness] 工具执行结果: {str(tool_result)[:100]}...")
                    trace_logs.append({
                        "iteration": iteration, "event": "tool_execute",
                        "tool": action.tool_name, "result": tool_result
                    })

                # 5. 添加 tool 消息
                tool_msg = {
                    "role": "tool",
                    "tool_call_id": action.tool_call_id,
                    "name": action.tool_name,
                    "content": str(tool_result)
                }
                memory.add_message(tool_msg)

            raise RuntimeError(f"达到最大迭代次数 ({config.max_iterations})，任务未完成。")

        except Exception as e:
            trace_logs.append({"event": "error", "message": str(e)})
            raise e
        finally:
            log_file = os.path.join(self.log_dir, f"task_{task_id}.json")
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(trace_logs, f, ensure_ascii=False, indent=2)
            print(f"[Harness] 执行记录已保存至: logs/task_{task_id}.json")