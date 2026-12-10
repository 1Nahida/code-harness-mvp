# app/security/guard.py
import os


class SecurityGuard:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.workspace = os.path.dirname(os.path.dirname(current_dir))
        self.sandbox_dir = os.path.join(self.workspace, "sandbox")

        # 自动创建 sandbox 目录
        os.makedirs(self.sandbox_dir, exist_ok=True)
        print(f"[Guard] 工作区锁定为: {self.workspace}")
        print(f"[Guard] 沙箱目录为: {self.sandbox_dir}")

    def check_permission(self, tool_name: str, args: dict):
        # --- 新增：前置敏感文件拦截 ---
        # 兼容 read_file, write_file, run_python 等带有路径参数的工具
        target_path = args.get("filepath") or args.get("dirpath", "")
        if target_path:
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))
            # 定义绝对不允许碰的敏感目录/文件
            forbidden_keywords = [".env", ".git", ".venv", "__pycache__", "logs"]
            if any(keyword in abs_path for keyword in forbidden_keywords):
                return False, f"安全拒绝！禁止访问系统敏感配置或缓存目录 ({target_path})"
        # ------------------------------

        # 1. 读文件限制
        if tool_name == "read_file":
            target_path = args.get("filepath", "")
            if not target_path:
                return False, "未提供文件路径"
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))
            if not abs_path.startswith(self.workspace):
                return False, f"安全拒绝：越权访问工作区之外的路径 ({abs_path})"

        # 2. 写文件限制（必须写在 sandbox 里）
        elif tool_name == "write_file":
            target_path = args.get("filepath", "")
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))
            if not abs_path.startswith(self.sandbox_dir):
                return False, f"安全拒绝：只能将文件写入 sandbox 临时目录，不能直接覆盖源码 ({abs_path})"

        # 3. 执行代码限制（只能执行 sandbox 里的代码）
        elif tool_name == "run_python":
            target_path = args.get("filepath", "")
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))
            if not abs_path.startswith(self.sandbox_dir):
                return False, f"安全拒绝：只能执行 sandbox 目录内的代码 ({abs_path})"

        # 4. 静态检查限制（只能检查 sandbox 里的代码）
        elif tool_name == "run_linter":
            target_path = args.get("filepath", "")
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))
            if not abs_path.startswith(self.sandbox_dir):
                return False, f"安全拒绝：只能检查 sandbox 目录内的文件 ({abs_path})"

        return True, ""


guard = SecurityGuard()