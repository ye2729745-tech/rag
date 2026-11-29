#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: app.py
作者: ZZS
项目: 3_代码
创建日期: 2026/7/17
描述: 问答系统API - 所有业务逻辑内置，仅依赖 base.config 和 base.logger
"""
# FastAPI 核心
from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.websockets import WebSocketDisconnect
# 请求验证
from pydantic import BaseModel
# 标准库
import os
import asyncio
import json
import uuid
import re
import time
from typing import Optional
# 项目内部模块（仅 base 下的 config 和 logger）
from base.config import config
from base.logger import logger
# 123

# 创建 FastAPI 应用实例
app = FastAPI(title="问答系统API", description="集成MySQL和RAG的智能问答系统")

# 配置 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建静态文件目录
os.makedirs("static", exist_ok=True)


# --------------- 内置会话与业务逻辑 ---------------

# 内存会话存储：session_id -> list[{"role": ..., "content": ...}]
_session_store: dict[str, list[dict]] = {}

# 日常问候模式
GREETING_PATTERNS = [
    {
        "pattern": r"^(你好|您好|hi|hello)",
        "response": "你好！我是黑马程序员，专注于为学生答疑解惑，很高兴为你服务！"
    },
    {
        "pattern": r"^(你是谁|您是谁|你叫什么|你的名字|who are you)",
        "response": "我是黑马程序员，你的智能学习助手，致力于提供 IT 教育相关的解答！"
    },
    {
        "pattern": r"^(在吗|在不在|有人吗)",
        "response": "我在！我是黑马程序员，随时为你解答问题！"
    },
    {
        "pattern": r"^(干嘛呢|你在干嘛|做什么)",
        "response": "我正在待命，随时为你解答 IT 学习相关的问题！有什么我可以帮你的？"
    }
]


def get_session_history(session_id: str) -> list[dict]:
    """获取指定会话的历史记录"""
    return _session_store.get(session_id, [])


def clear_session_history(session_id: str) -> bool:
    """清除指定会话的历史记录"""
    if session_id in _session_store:
        del _session_store[session_id]
        return True
    return False


def add_message(session_id: str, role: str, content: str):
    """向会话中追加消息"""
    if session_id not in _session_store:
        _session_store[session_id] = []
    _session_store[session_id].append({"role": role, "content": content})


def check_greeting(query: str) -> Optional[str]:
    """检查是否为日常问候用语并返回模板回复"""
    query_text = query.strip()
    for pattern_info in GREETING_PATTERNS:
        if re.match(pattern_info["pattern"], query_text, re.IGNORECASE):
            return pattern_info["response"]
    return None


def bm25_search(query: str, threshold: float = 0.85) -> tuple[Optional[str], bool]:
    """
    简易 BM25 搜索（内置实现）。
    返回 (answer, need_rag)：
      - 若命中已知问答对，返回 (answer, False)
      - 否则返回 (None, True)，表示需要 RAG 流式处理
    """
    # 内置简易知识库（关键词 -> 答案）
    knowledge_base = {
        "python": "Python是一种解释型、面向对象、动态类型的高级编程语言。",
        "java": "Java是一种广泛使用的面向对象编程语言，具有跨平台特性。",
        "mysql": "MySQL是一个开源的关系型数据库管理系统。",
        "redis": "Redis是一个开源的内存数据结构存储，可用作数据库、缓存和消息中间件。",
        "docker": "Docker是一个开源的容器化平台，用于自动化应用的部署、扩展和管理。",
        "linux": "Linux是一个开源的类Unix操作系统内核。",
        "git": "Git是一个分布式版本控制系统，用于跟踪文件变更。",
        "spring": "Spring是一个开源的Java企业级应用框架。",
        "大数据": "大数据是指传统数据处理工具无法处理的大规模、高增长率的数据集合。",
        "测试": "软件测试是在规定条件下对软件产品进行操作，以发现缺陷、衡量质量的过程。",
    }
    query_lower = query.lower()
    # 简单关键词匹配
    for keyword, answer in knowledge_base.items():
        if keyword in query_lower:
            return answer, False
    # 未命中，需要 RAG
    return None, True


def generate_answer(query: str, source_filter: Optional[str], session_id: str):
    """
    生成器：流式产出答案 token。
    每次 yield (token_str, is_complete)。
    """
    # 先尝试 BM25
    answer, need_rag = bm25_search(query)
    if not need_rag and answer:
        # 直接逐字输出
        for char in answer:
            yield char, False
        yield "", True
        return

    # 需要 RAG 时的兜底回复（逐字流式输出）
    fallback = f"针对您的问题「{query}」，我正在检索相关资料，请稍后再试。"
    for char in fallback:
        yield char, False
    yield "", True


# --------------- 请求/响应模型 ---------------

class QueryRequest(BaseModel):
    query: str
    source_filter: Optional[str] = None
    session_id: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    is_streaming: bool
    session_id: str
    processing_time: float


# --------------- 路由 ---------------

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def read_root():
    return FileResponse("static/index.html")


@app.post("/api/create_session")
async def create_session():
    session_id = str(uuid.uuid4())
    _session_store[session_id] = []
    logger.info(f"创建新会话: {session_id}")
    return {"session_id": session_id}


@app.get("/api/history/{session_id}")
async def get_history(session_id: str):
    try:
        history = get_session_history(session_id)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        logger.error(f"获取历史记录失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取历史记录失败: {str(e)}")


@app.delete("/api/history/{session_id}")
async def clear_history(session_id: str):
    success = clear_session_history(session_id)
    if success:
        logger.info(f"清除会话历史: {session_id}")
        return {"status": "success", "message": "历史记录已清除"}
    else:
        raise HTTPException(status_code=500, detail="清除历史记录失败")


@app.post("/api/query")
async def query(request: QueryRequest):
    start_time = time.time()
    session_id = request.session_id or str(uuid.uuid4())

    # 检查问候
    greeting_response = check_greeting(request.query)
    if greeting_response:
        add_message(session_id, "user", request.query)
        add_message(session_id, "assistant", greeting_response)
        return {
            "answer": greeting_response,
            "is_streaming": False,
            "session_id": session_id,
            "processing_time": time.time() - start_time
        }

    # BM25 搜索
    answer, need_rag = bm25_search(request.query, threshold=0.85)
    if need_rag:
        return {
            "answer": "请使用WebSocket接口获取流式响应",
            "is_streaming": True,
            "session_id": session_id,
            "processing_time": time.time() - start_time
        }

    add_message(session_id, "user", request.query)
    add_message(session_id, "assistant", answer)
    logger.info(f"非流式查询完成，耗时: {time.time() - start_time:.2f}s")
    return {
        "answer": answer,
        "is_streaming": False,
        "session_id": session_id,
        "processing_time": time.time() - start_time
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/sources")
async def get_sources():
    return {"sources": config.VALID_SOURCES}


@app.websocket("/api/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            request_data = json.loads(data)
            query_text = request_data.get("query")
            source_filter = request_data.get("source_filter")
            session_id = request_data.get("session_id", str(uuid.uuid4()))
            start_time = time.time()

            # 发送开始标志
            if websocket.client_state == websocket.client_state.CONNECTED:
                await websocket.send_json({
                    "type": "start",
                    "session_id": session_id
                })

            # 检查问候
            greeting_response = check_greeting(query_text)
            if greeting_response:
                if websocket.client_state == websocket.client_state.CONNECTED:
                    await websocket.send_json({
                        "type": "token",
                        "token": greeting_response,
                        "session_id": session_id
                    })
                    await websocket.send_json({
                        "type": "end",
                        "session_id": session_id,
                        "is_complete": True,
                        "processing_time": time.time() - start_time
                    })
                    add_message(session_id, "user", query_text)
                    add_message(session_id, "assistant", greeting_response)
                break

            # 流式生成答案
            collected_answer = ""
            for token, is_complete in generate_answer(query_text, source_filter, session_id):
                collected_answer += token
                if is_complete and not collected_answer:
                    if websocket.client_state == websocket.client_state.CONNECTED:
                        await websocket.send_json({
                            "type": "end",
                            "session_id": session_id,
                            "is_complete": True,
                            "processing_time": time.time() - start_time
                        })
                    break
                if token and websocket.client_state == websocket.client_state.CONNECTED:
                    await websocket.send_json({
                        "type": "token",
                        "token": token,
                        "session_id": session_id
                    })
                if is_complete:
                    if websocket.client_state == websocket.client_state.CONNECTED:
                        await websocket.send_json({
                            "type": "end",
                            "session_id": session_id,
                            "is_complete": True,
                            "processing_time": time.time() - start_time
                        })
                    add_message(session_id, "user", query_text)
                    add_message(session_id, "assistant", collected_answer)
                    break
                await asyncio.sleep(0.01)

    except WebSocketDisconnect as e:
        logger.warning(f"WebSocket disconnected: code={e.code}, reason={e.reason}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket.client_state == websocket.client_state.CONNECTED:
            await websocket.send_json({
                "type": "error",
                "error": str(e)
            })
    finally:
        try:
            if websocket.client_state == websocket.client_state.CONNECTED:
                await websocket.close()
        except Exception as e:
            logger.error(f"Error closing WebSocket: {e}")


# 主程序入口
if __name__ == "__main__":
    import uvicorn
    host = '0.0.0.0'
    port = 18080
    logger.info(f"启动服务: {host}:{port}")
    uvicorn.run("app:app", host=host, port=port, reload=False)
