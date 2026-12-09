# 架构与开发决策记录 (Architecture Decision Records)

此文档记录项目开发过程中拍板的重要原则与取舍。

## 1. 项目结构与定位
- **根目录**：保留 `code-harness-mvp/`，不按原设计文档重建 `code-review-agent/`。
- **内部结构**：采用 `app/` 包结构（包含 `core/`, `models/`, `tools/`, `security/`），吸收原框架中的 `config.py`, `prompt.py` 等职责。
- **MVP 交付形态**：仅做 argparse CLI 命令行工具。暂不做 FastAPI 服务、不做多 Agent 协作、不接 Anthropic。

## 2. 核心循环与工具协议
- **工具调用**：优先验证模型的 Native Tool Calling；Harness 内部统一转换为 `Action` 结构。若模型不兼容，则降级为强制输出结构化 JSON。
- **推理字段**：不使用完整 CoT（内部推理），统一使用简短的 `reasoning_summary` 或行动说明。

## 3. 安全与权限 (Guard)
- **M1 阶段**：仅实现 `read_file`，**严禁直接写源文件**。
- **M2 阶段**：引入 `write_patch`，必须在临时工作区执行（Proposed/Validated/Applied Patch 分离）。
- 明确 MVP 的 subprocess + 临时目录**不是真正的安全沙箱**，仅做路径白名单与超时控制。

## 4. 依赖与工具链策略
- **依赖降级**：由于网络问题，先用标准库 `os.environ` 和 `urllib` 实现核心逻辑。后续再平滑替换为 `openai` SDK。
- **静态检查**：MVP 仅支持 Python，后续接入 Ruff，不引入 Pylint/ESLint。
- **测试反馈**：必须基于 `samples/` 中的 Bug 样例和 `pytest` 用例进行客观裁决。