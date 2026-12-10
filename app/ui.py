# app/ui.py
import streamlit as st
import requests
import json
import os

st.set_page_config(page_title="Code-Harness-MVP", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stChatInput {background-color: transparent;}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.title("🤖 Code-Harness")
    if st.button("➕ 新会话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown("### ⚙️ 工作区")
    st.markdown("- 📁 `sandbox/` (只读/写入)")
    st.markdown("- 📁 `samples/` (只读)")

if not st.session_state.messages:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center;'>探索未至之境</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>基于纯手写 Harness 架构的智能代码审查与修复 Agent</p>",
                unsafe_allow_html=True)

# 渲染历史记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "🤖"):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            # 1. 把日志放在可折叠的 status 中
            if "logs" in msg and msg["logs"]:
                with st.status("执行过程追踪", state="complete", expanded=False):
                    st.code(msg["logs"], language="bash")
            # 2. 最终结论永远在外部显示，不受折叠影响
            if "result" in msg and msg["result"]:
                st.markdown(msg["result"])
            if "code" in msg and msg["code"]:
                st.markdown("### 📄 修复后的代码 (`sandbox/fixed.py`)")
                st.code(msg["code"], language="python")

# 底部输入框
if prompt := st.chat_input("描述你想要构建的内容，或让 Agent 修复代码..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):
        logs = ""
        final_result = ""
        has_write_op = False

        # 日志区域
        with st.status("溟月正在思考并执行中...", expanded=True) as status_box:
            log_placeholder = st.empty()
            try:
                response = requests.post("http://127.0.0.1:8000/api/run", json={"task": prompt}, stream=True)
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith("data: "):
                            data = json.loads(decoded_line[6:])
                            text = data.get("text", "")

                            # 加上 strip()，防止前面的换行符导致判断失败
                            if text.strip().startswith("[FINAL_RESULT]"):
                                final_result = text.replace("[FINAL_RESULT]", "").strip()
                                status_box.update(label="✅ 执行完成", state="complete", expanded=False)
                            elif text.strip().startswith("[ERROR]"):
                                st.error(text.replace("[ERROR]", "").strip())
                                status_box.update(label="❌ 执行失败", state="error")
                            else:
                                logs += text
                                if "准备执行工具: write_file" in text:
                                    has_write_op = True
                                log_placeholder.code(logs + "█", language="bash")

                status_box.update(label="✅ 执行完成", state="complete", expanded=False)
            except Exception as e:
                st.error(f"连接后端失败。错误: {e}")
                status_box.update(label="❌ 连接失败", state="error")

        # 以下内容和 status_box 同级，会一直显示
        if final_result:
            st.markdown(final_result)

        code_content = ""
        if has_write_op:
            sandbox_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sandbox",
                                        "fixed.py")
            if os.path.exists(sandbox_file):
                with open(sandbox_file, "r", encoding="utf-8") as f:
                    code_content = f.read()
                st.markdown("### 📄 修复后的代码")
                st.code(code_content, language="python")

        st.session_state.messages.append({
            "role": "assistant",
            "logs": logs,
            "result": final_result,
            "code": code_content
        })