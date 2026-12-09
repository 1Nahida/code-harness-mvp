# app/tools/registry.py
class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, name: str, description: str, parameters: dict, func):
        """注册工具"""
        self.tools[name] = {
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": parameters
                }
            },
            "func": func
        }

    def get_schemas(self):
        """获取所有工具的 Schema 列表，用于发给模型"""
        return [t["schema"] for t in self.tools.values()]

    def execute(self, name: str, args: dict):
        """执行工具，并捕获异常，保证 Harness 不会崩"""
        if name not in self.tools:
            return f"Error: 找不到工具 '{name}'"
        try:
            # 执行绑定的函数
            result = self.tools[name]["func"](**args)
            return str(result)
        except Exception as e:
            return f"Error: 工具 '{name}' 执行失败, 原因: {str(e)}"

# 全局唯一的注册中心
registry = ToolRegistry()