# sandbox/fixed.py
def add_numbers(a, b):
    return a + b  # 修复：使用加法而非减法


if __name__ == "__main__":
    print(f"测试 1: 1 + 2 = {add_numbers(1, 2)}")
    assert add_numbers(1, 2) == 3, "测试失败: 1 + 2 应该等于 3"

    # 额外补充的边界检查
    assert add_numbers(0, 0) == 0
    assert add_numbers(-1, 1) == 0
    assert add_numbers(-2, -3) == -5
    assert add_numbers(1.5, 2.5) == 4.0
    print("测试全部通过！")
