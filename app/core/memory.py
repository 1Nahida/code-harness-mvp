# app/core/memory.py

class MemoryManager:
    def __init__(self, system_prompt: str, max_turns: int = 3):
        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.messages = [
            {"role": "system", "content": system_prompt}
        ]

    def add_message(self, message: dict):
        self.messages.append(message)
        self._truncate()

    def add_user_message(self, content: str):
        self.messages.append({"role": "user", "content": content})
        self._truncate()

    def get_messages(self) -> list:
        return self.messages

    def _truncate(self):
        """核心裁剪逻辑"""
        user_indices = [i for i, msg in enumerate(self.messages) if msg.get("role") == "user"]

        # 1. 如果是多轮对话（出现了多个 user 消息）
        if len(user_indices) > 1:
            if len(user_indices) > self.max_turns:
                start_index = user_indices[-self.max_turns]
                self.messages = [self.messages[0]] + self.messages[start_index:]
                print(f"[Memory] 触发多轮对话裁剪，保留最近 {self.max_turns} 轮。")
            return

        # 2. 如果是单次任务内的长循环 ReAct
        # 我们统计带有 tool_calls 的 assistant 消息数量（即模型执行了几步动作）
        action_indices = [i for i, msg in enumerate(self.messages) if
                          msg.get("role") == "assistant" and msg.get("tool_calls")]

        if len(action_indices) > self.max_turns:
            # 确定要保留的最近的几步动作的起始索引
            start_index = action_indices[-self.max_turns]

            # 找到 start_index 之前最近的一个 user 消息（也就是最初的任务），必须保留它
            last_user_idx = 0
            for i in range(start_index, -1, -1):
                if self.messages[i].get("role") == "user":
                    last_user_idx = i
                    break

            # 重组消息：System + 最初的 User 任务 + 最近的 N 步执行过程
            # 这样既不会切断 asst/tool 配对，也不会让模型忘记任务目标
            self.messages = [self.messages[0]] + self.messages[last_user_idx:last_user_idx + 1] + self.messages[
                start_index:]
            print(f"[Memory] 触发单轮任务动作裁剪，保留最近 {self.max_turns} 步执行过程。")