# samples/bug1.py
def add_numbers(a, b):
    return a - b  # Bug: 应该是 a + b

if __name__ == "__main__":
    print(f"测试 1: 1 + 2 = {add_numbers(1, 2)}")
    assert add_numbers(1, 2) == 3, "测试失败: 1 + 2 应该等于 3"
    print("测试全部通过！")