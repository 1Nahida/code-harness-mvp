# app/models/base.py
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class Action:
    """Harness 内部统一解析的动作结构"""
    tool_name: str = ""
    arguments: Dict[str, Any] = None
    reasoning_summary: str = ""
    finish: bool = False
    final_result: Optional[str] = None
    tool_call_id: Optional[str] = None  # 新增：用于回填标准协议
    raw_message: Optional[Dict] = None  # 新增：记录模型原始回复

class BaseModel:
    def chat(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None) -> Action:
        raise NotImplementedError