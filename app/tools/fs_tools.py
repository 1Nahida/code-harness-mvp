# app/tools/fs_tools.py
import os
from .registry import registry
from app.security.guard import guard  # 引入守卫


def read_file(filepath: str):
    # 动态拼接出绝对路径
    abs_path = os.path.abspath(os.path.join(guard.workspace, filepath))

    if not os.path.exists(abs_path):
        return f"Error: 文件不存在 {abs_path}"

    try:
        with open(abs_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error: 读取失败 {str(e)}"


registry.register(
    name="read_file",
    description="读取指定路径的源代码文件。只能读取项目工作区内的文件。",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {
                "type": "string",
                "description": "要读取的文件路径，例如 'app/main.py' 或 'samples/bug1.py'"
            }
        },
        "required": ["filepath"]
    },
    func=read_file
)