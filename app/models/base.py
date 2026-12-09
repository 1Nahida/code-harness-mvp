# app/models/base.py
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class Action:
    tool_name: str = ""
    arguments: Dict[str, Any] = None
    reasoning_summary: str = ""
    finish: bool = False
    final_result: Optional[str] = None
    tool_call_id: Optional[str] = None
    raw_message: Optional[Dict] = None

class BaseModel:
    def chat(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None) -> Action:
        raise NotImplementedError