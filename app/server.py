# app/server.py
import sys
import asyncio
import threading
import json
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core.harness import Harness
from app.config import config

app = FastAPI(title="Code-Harness-MVP API")

# 定义一个自定义的输出流，用来拦截 print
class LogStream:
    def __init__(self, loop, queue):
        self.loop = loop
        self.queue = queue

    def write(self, text):
        if text.strip(): # 忽略空白行
            # 把文本安全地放进异步队列
            asyncio.run_coroutine_threadsafe(self.queue.put(text), self.loop)

    def flush(self):
        pass

class TaskRequest(BaseModel):
    task: str

@app.post("/api/run")
async def run_agent(request: TaskRequest):
    queue = asyncio.Queue()
    loop = asyncio.get_running_loop()
    log_stream = LogStream(loop, queue)

    # 在后台线程执行 Harness，避免阻塞 FastAPI
    def run_task():
        old_stdout = sys.stdout
        sys.stdout = log_stream # 劫持 print 输出
        try:
            config.validate()
            agent = Harness()
            result = agent.run(request.task)
            # 任务结束后，把最终结果也塞进队列
            asyncio.run_coroutine_threadsafe(queue.put(f"\n[FINAL_RESULT]{result}"), loop)
        except Exception as e:
            asyncio.run_coroutine_threadsafe(queue.put(f"\n[ERROR]{str(e)}"), loop)
        finally:
            sys.stdout = old_stdout # 恢复
            asyncio.run_coroutine_threadsafe(queue.put(None), loop) # 发送结束信号

    # 启动后台线程
    threading.Thread(target=run_task, daemon=True).start()

    # 流式生成器：不断从队列里取数据发给前端
    async def event_generator():
        while True:
            item = await queue.get()
            if item is None:
                break
            yield f"data: {json.dumps({'text': item})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")