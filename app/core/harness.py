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
        task_id = str(uuid.uuid4())[:8]  # 生成一个短的任务ID
        print(f"\n[Harness] 接收到任务 (Task ID: {task_id}): {task}")

        # 用于记录黑匣子日志的列表
        trace_logs = [{
            "timestamp": datetime.now().isoformat(),
            "event": "task_start",
            "task": task
        }]

        messages = [
            {"role": "system", "content": "你是一个智能代码助手。请使用工具来完成任务。"},
            {"role": "user", "content": task}
        ]

        try:
            for iteration in range(1, config.max_iterations + 1):
                print(f"\n--- 迭代第 {iteration} 轮 ---")

                tools_schema = registry.get_schemas()
                action = self.model.chat(messages, tools=tools_schema)

                # 记录模型的回复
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

                if action.raw_message:
                    messages.append(action.raw_message)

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

                messages.append({
                    "role": "tool",
                    "tool_call_id": action.tool_call_id,
                    "name": action.tool_name,
                    "content": str(tool_result)
                })

            raise RuntimeError(f"达到最大迭代次数 ({config.max_iterations})，任务未完成。")

        except Exception as e:
            trace_logs.append({"event": "error", "message": str(e)})
            raise e
        finally:
            # 无论成功还是报错，最后都把日志写入文件
            log_file = os.path.join(self.log_dir, f"task_{task_id}.json")
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(trace_logs, f, ensure_ascii=False, indent=2)
            print(f"[Harness] 执行记录已保存至: logs/task_{task_id}.json")