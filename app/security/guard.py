# app/security/guard.py
import os


class SecurityGuard:
    def __init__(self):
        # 当前文件是 app/security/guard.py，往上两级就是项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.workspace = os.path.dirname(os.path.dirname(current_dir))
        print(f"[Guard] 工作区安全限制锁定为: {self.workspace}")

    def check_permission(self, tool_name: str, args: dict):
        if tool_name == "read_file":
            target_path = args.get("filepath", "")
            if not target_path:
                return False, "未提供文件路径"

            # 将模型给的相对路径，基于 workspace 转换为绝对路径
            abs_path = os.path.abspath(os.path.join(self.workspace, target_path))

            if not abs_path.startswith(self.workspace):
                return False, f"安全拒绝：越权访问工作区之外的路径 ({abs_path})"

        return True, ""


# 这一行非常重要！把它实例化成全局单例门卫
guard = SecurityGuard()