# app/tools/sandbox_tools.py
import os
import subprocess
import sys
from .registry import registry
from app.security.guard import guard

def write_file(filepath: str, content: str):
    abs_path = os.path.abspath(os.path.join(guard.workspace, filepath))
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"成功：文件已写入 {filepath}"
    except Exception as e:
        return f"Error: 写入失败 {str(e)}"


def run_python(filepath: str):
    abs_path = os.path.abspath(os.path.join(guard.workspace, filepath))
    try:
        # 强制子进程使用 UTF-8 编码输出
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        result = subprocess.run(
            [sys.executable, abs_path],
            capture_output=True,
            text=True,
            timeout=10,
            encoding="utf-8",
            errors="replace",
            env=env  # 注入环境变量
        )
        if result.returncode == 0:
            return f"执行成功。输出:\n{result.stdout}"
        else:
            return f"执行失败。错误输出:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: 代码执行超时 (超过10秒)"
    except Exception as e:
        return f"Error: 执行失败 {str(e)}"


def run_linter(filepath: str):
    abs_path = os.path.abspath(os.path.join(guard.workspace, filepath))
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        result = subprocess.run(
            [sys.executable, "-m", "ruff", "check", abs_path],
            capture_output=True,
            text=True,
            timeout=30,
            encoding="utf-8",
            errors="replace",
            env=env
        )
        if result.returncode == 0:
            return f"检查通过，未发现代码规范问题。输出:\n{result.stdout}"
        else:
            return f"检查未通过。输出:\n{result.stdout}{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: 静态检查超时 (超过30秒)"
    except Exception as e:
        return f"Error: 静态检查失败 {str(e)}"

# 注册工具
registry.register(
    name="write_file",
    description="将代码写入到指定的文件。注意：只能写入 sandbox/ 目录，绝不能覆盖原始 samples/ 文件。",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {"type": "string", "description": "文件路径，如 'sandbox/fixed.py'"},
            "content": {"type": "string", "description": "完整的文件内容"}
        },
        "required": ["filepath", "content"]
    },
    func=write_file
)

registry.register(
    name="run_python",
    description="运行指定的 Python 文件，获取执行结果（成功输出或报错）。只能运行 sandbox/ 目录下的文件。",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {"type": "string", "description": "要运行的 Python 文件路径，如 'sandbox/fixed.py'"}
        },
        "required": ["filepath"]
    },
    func=run_python
)

registry.register(
    name="run_linter",
    description="使用 Ruff 对指定的 Python 文件执行静态代码检查（如未使用的导入、未定义变量等），只能检查 sandbox/ 目录下的文件。",
    parameters={
        "type": "object",
        "properties": {
            "filepath": {"type": "string", "description": "要检查的 Python 文件路径，如 'sandbox/fixed.py'"}
        },
        "required": ["filepath"]
    },
    func=run_linter
)