# 环境与状态基线清单 (Project Baseline)

此文档记录 `code-harness-mvp` 项目启动初期的真实环境状态，后续代码实现以此为准。

## 1. 基础环境
- OS: Windows
- IDE: PyCharm
- Python 版本: 3.11
- 虚拟环境: `D:\desktop\Study_Pro\code-harness-mvp\.venv`
- 解释器路径: `D:\desktop\Study_Pro\code-harness-mvp\.venv\Scripts\python.exe`
- 提示符状态: 终端同时激活了 `(base) (.venv)`，但经确认 Python 解释器正确指向 `.venv`。

## 2. 目录与文件现状
- Git 已初始化 (Initialized)。
- 已有目录: `app/` (空)、`samples/`、`tests/`、`.venv/`。
- 已有文件: `.env.example`、`.gitignore`、`README.md`、`requirements.txt`。
- `requirements.txt` 内容: `openai`, `python-dotenv`, `pydantic`, `pytest`, `ruff`。

## 3. 依赖状态
- 当前 `.venv` 环境中**未安装**任何 `requirements.txt` 中的第三方依赖。
- 开发策略：优先使用标准库搭建零依赖骨架，依赖安装不阻塞主流程。

## 4. 环境变量
- 当前系统/用户环境变量中仅发现 `DEEPSEEK_API_KEY`。
- 缺失: `DEEPSEEK_BASE_URL`, `QWEN_API_KEY`, `QWEN_BASE_URL`, `MODEL_PROVIDER`。
- 原则：代码中必须对缺失变量做容错处理。

## 5. 本地模型 (Ollama)
- 实际可用的模型标签为: `qwen3.5:9b` (全小写)。
- 另有: `bge-m3:latest`, `qwen2.5:7b`, `nomic-embed-text:latest`。