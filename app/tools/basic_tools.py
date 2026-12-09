# app/tools/basic_tools.py
import datetime
from .registry import registry

def get_time():
    """获取当前系统时间"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 将工具注册到中心
registry.register(
    name="get_time",
    description="获取当前的本地系统时间",
    parameters={
        "type": "object",
        "properties": {}, # 该工具不需要任何参数
        "required": []
    },
    func=get_time
)