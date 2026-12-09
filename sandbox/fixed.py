# sandbox/fixed.py
def add_numbers(a, b):
    return a + b  # 修复: 使用加法

if __name__ == "__main__":
    print(f"测试 1: 1 + 2 = {add_numbers(1, 2)}")
    assert add_numbers(1, 2) == 3, "测试失败: 1 + 2 应该等于 3"
    print("测试全部通过！")
