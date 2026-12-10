# Code-Harness-MVP

> 智能代码审查与修复 Agent —— 一个纯手写的最小化 Agent Harness（驾驭工程）框架

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Framework](https://img.shields.io/badge/Agent%20Framework-None-success)
![Status](https://img.shields.io/badge/Status-MVP-orange)

本项目不依赖 LangChain 等第三方 Agent 框架，从零打通大模型的 **Tool Calling、执行控制、安全门禁与反馈迭代** 闭环。

---

## 📖 目录

- [项目背景](#-项目背景)
- [核心特性](#-核心特性)
- [系统架构](#-系统架构)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [权限与安全声明](#-权限与安全声明)
- [后续规划](#-后续规划)
- [相关文档](#-相关文档)

---

## 💡 项目背景

`Agent = Model + Harness`

大模型（Model）只负责"思考"，而真正的工程落地，需要一层名为 **Harness** 的外壳来负责：循环驱动、工具调度、权限门禁、上下文记忆与执行记录。

本项目以「代码审查与自动修复」为业务场景，深度拆解并实现了一个具备工业级理念的最小化 Harness。

## ✨ 核心特性

| 特性 | 说明 |
| --- | --- |
| **零框架依赖** | 核心主循环、工具注册中心（Registry）、权限网关（Guard）均由 Python 原生实现 |
| **多模型工厂切换** | 通过配置一键无缝切换云端大模型（DeepSeek）与本地模型（Ollama Qwen） |
| **动态工具调用** | 支持模型根据需求自主发起工具调用（读取代码、写入沙箱、执行测试） |
| **上下文记忆管理** | 基于「对话轮次」的滑动窗口裁剪（`app/core/memory.py`），智能保留 System Prompt 与最近的执行动作，防止长循环导致 Token 爆炸；裁剪时具备工具调用保护机制，绝不切断 `tool_calls` 与 `tool` 消息的配对关系 |
| **静态代码检查** | 内置 `run_linter` 工具，基于 Ruff 检查代码规范（如未使用的导入），与运行测试共同构成质量门禁 |
| **沙箱与安全门禁** | 严格限制模型读写范围，高危操作自动拦截；模型修改仅限 `sandbox/` 目录，**绝不覆盖宿主源码**；新增敏感文件黑名单拦截（`.env`、`.git`、`.venv`、`logs` 等），防止 API Key 等机密信息泄露 |
| **自动化验证闭环** | 遵循 ReAct 范式：模型写代码 → 沙箱执行 → 捕获报错 → 自动回填修正 → 规范检查 + 运行验证 → 通过后终止 |
| **全链路可观测** | 每一次动作、工具结果、门禁决策自动落盘为 JSON 审计日志 |
| **全栈 Web 架构与流式交互** | 采用 Streamlit + FastAPI 前后端分离架构；通过 SSE（Server-Sent Events）实时推送 Agent 的思考日志，提供类似 ChatGPT 的聊天式 UI |

## 🗂️ 系统架构

```text
Web UI (Streamlit 前端)
  │  HTTP POST /api/run
  ▼
FastAPI (SSE 网关) ── 实时推送 Agent 思考日志
  │
  ▼
Harness (主循环) ── 控制迭代次数 / 状态机切换
  │
  ├── Model (工厂模式) ──▶ DeepSeek 云端 / Ollama 本地
  ├── Tools (注册中心) ──▶ read_file / write_file / run_python / run_linter / get_time
  ├── Guard (安全门禁) ──▶ 路径越权防御 / 写操作限制 / 敏感文件黑名单
  └── Memory (上下文) ──▶ 滑动窗口裁剪 / 标准化 Tool 协议回填
```

## 📁 项目结构

```text
code-harness-mvp/
├── app/
│   ├── cli.py              # 命令行入口
│   ├── config.py           # 环境变量与配置校验
│   ├── server.py           # FastAPI SSE 网关
│   ├── ui.py               # Streamlit 聊天式前端
│   ├── core/
│   │   ├── harness.py      # Agent 主循环（状态机 + ReAct）
│   │   └── memory.py       # 上下文记忆管理（滑动窗口裁剪）
│   ├── models/             # 模型层（工厂模式）
│   │   ├── base.py
│   │   ├── deepseek.py
│   │   ├── ollama.py
│   │   └── factory.py
│   ├── security/
│   │   └── guard.py        # 权限网关与路径越权防御
│   └── tools/              # 工具注册中心与工具实现
│       ├── registry.py
│       ├── fs_tools.py
│       ├── sandbox_tools.py
│       └── basic_tools.py
├── samples/                # 待审查的示例代码（含 bug）
├── sandbox/                # Agent 唯一可写入的工作目录（运行时生成）
├── docs/                   # 设计决策与项目基线文档
├── requirements.txt
└── .env.example
```

## 🚀 快速开始

### 1. 环境准备

- Python 3.10+
- 建议先创建并激活虚拟环境

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 2. 安装依赖

```bash
pip install openai python-dotenv ruff fastapi uvicorn streamlit
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env`，并填入你的模型凭证：

```env
MODEL_PROVIDER=deepseek

DEEPSEEK_API_KEY=sk-your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1

# 可选：本地 Ollama 模型
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3.5:9b
```

> **提示**：若切换至本地 Ollama 模型，请将 `MODEL_PROVIDER` 设为 `ollama`，并确保本地 Ollama 服务已启动。

### 4. 启动 Web UI

前后端分离部署，需要同时启动两个终端：

**终端 1：启动 FastAPI 后端（SSE 网关）**

```bash
uvicorn app.server:app --reload
```

**终端 2：启动 Streamlit 前端**

```bash
streamlit run app/ui.py
```

启动后访问终端 2 提示的地址（默认 `http://localhost:8501`），在聊天框中输入任务即可。例如使用内置示例代码（`samples/bug1.py` 中包含一个加法 bug）进行验证：

```text
请读取 samples/bug1.py，找出 bug，修复后写入 sandbox/fixed.py 并运行验证。
```

### 5. 查看运行记录

Agent 的思考过程与工具调用日志会通过 SSE 实时推送到前端聊天窗口。每次运行的完整轨迹（思考过程、工具调用、门禁决策）同时会以 JSON 形式保存在 `logs/` 目录下，便于回放与审计。

## 🛡️ 权限与安全声明

- **非真沙箱**：本项目的 `sandbox/` 与 `subprocess` 机制仅用于隔离直接副作用，并非真正的安全容器。请勿在宿主机直接运行不可信代码。
- **密钥安全**：`.env`、`logs/`、`sandbox/` 均已加入 `.gitignore`，请勿将真实 API Key 或运行数据提交至版本库。

## 🗺️ 后续规划

- [x] 引入 Ruff 作为静态代码检查工具（Linter），丰富反馈验证手段
- [ ] 接入 DeepSeek-Flash 最新架构模型，优化 Token 成本
- [x] 增加多轮对话历史裁剪策略（Context Truncation）

## 📚 相关文档

- [项目基线](docs/PROJECT_BASELINE.md)
- [设计决策](docs/DECISIONS.md)

---

本项目主要为深入理解 Agent Harness 工程而构建。
