# samples/bug1.py
import os  # 这是一个没用的导入，Ruff 会报错

def add_numbers(a, b):
    return a - b  # Bug: 应该是 a + b

if __name__ == "__main__":
    print(f"测试 1: 1 + 2 = {add_numbers(1, 2)}")
    assert add_numbers(1, 2) == 3, "测试失败: 1 + 2 应该等于 3"
    print("测试全部通过！")