# 问答系统 API 接口文档

> 基于 FastAPI 构建的智能问答系统，集成 BM25 检索与 RAG 流式响应。
>
> 服务地址：`http://<host>:18080`

---

## 目录

| # | 接口 | 方法 | 路径 |
|---|------|------|------|
| 1 | [首页](#1-首页) | GET | `/` |
| 2 | [创建会话](#2-创建会话) | POST | `/api/create_session` |
| 3 | [获取历史记录](#3-获取历史记录) | GET | `/api/history/{session_id}` |
| 4 | [清除历史记录](#4-清除历史记录) | DELETE | `/api/history/{session_id}` |
| 5 | [非流式问答](#5-非流式问答) | POST | `/api/query` |
| 6 | [流式问答（WebSocket）](#6-流式问答websocket) | WebSocket | `/api/stream` |
| 7 | [健康检查](#7-健康检查) | GET | `/health` |
| 8 | [获取数据源列表](#8-获取数据源列表) | GET | `/api/sources` |

---

## 1. 首页

返回前端静态页面。

- **URL**：`/`
- **Method**：`GET`

### 响应

| 类型 | 说明 |
|------|------|
| `text/html` | 返回 `static/index.html` 页面 |

---

## 2. 创建会话

创建一个新的对话会话，返回唯一的 `session_id`。

- **URL**：`/api/create_session`
- **Method**：`POST`
- **Content-Type**：无需请求体

### 响应示例

```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `session_id` | `string` | 新创建的会话唯一标识（UUID v4） |

---

## 3. 获取历史记录

获取指定会话的全部聊天历史记录。

- **URL**：`/api/history/{session_id}`
- **Method**：`GET`

### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `session_id` | `string` | 是 | 会话 ID |

### 响应示例

```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "history": [
    { "role": "user", "content": "什么是Python？" },
    { "role": "assistant", "content": "Python是一种解释型、面向对象、动态类型的高级编程语言。" }
  ]
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `session_id` | `string` | 会话 ID |
| `history` | `array` | 消息列表，每条包含 `role` 和 `content` |
| `history[].role` | `string` | 角色：`user` 或 `assistant` |
| `history[].content` | `string` | 消息内容 |

### 错误响应

| 状态码 | 说明 |
|--------|------|
| `500` | 获取历史记录失败 |

---

## 4. 清除历史记录

清除指定会话的全部聊天记录。

- **URL**：`/api/history/{session_id}`
- **Method**：`DELETE`

### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `session_id` | `string` | 是 | 会话 ID |

### 响应示例

```json
{
  "status": "success",
  "message": "历史记录已清除"
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `status` | `string` | 操作状态：`success` |
| `message` | `string` | 提示信息 |

### 错误响应

| 状态码 | 说明 |
|--------|------|
| `500` | 清除历史记录失败（会话不存在） |

---

## 5. 非流式问答

提交问题并获取完整回答（非流式）。支持日常问候识别和 BM25 关键词匹配。

- **URL**：`/api/query`
- **Method**：`POST`
- **Content-Type**：`application/json`

### 请求参数（JSON Body）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | `string` | 是 | 用户提问内容 |
| `source_filter` | `string` | 否 | 数据源过滤条件 |
| `session_id` | `string` | 否 | 会话 ID；不传则自动创建新会话 |

### 请求示例

```json
{
  "query": "什么是Python？",
  "source_filter": null,
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

### 响应示例 — 命中知识库

```json
{
  "answer": "Python是一种解释型、面向对象、动态类型的高级编程语言。",
  "is_streaming": false,
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "processing_time": 0.02
}
```

### 响应示例 — 需要 RAG（流式）

```json
{
  "answer": "请使用WebSocket接口获取流式响应",
  "is_streaming": true,
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "processing_time": 0.01
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `answer` | `string` | 回答内容 |
| `is_streaming` | `boolean` | `true` 表示需要使用 WebSocket 接口获取流式回答 |
| `session_id` | `string` | 会话 ID |
| `processing_time` | `float` | 处理耗时（秒） |

---

## 6. 流式问答（WebSocket）

通过 WebSocket 连接实现流式问答，逐 token 返回回答内容。

- **URL**：`/api/stream`
- **Protocol**：`WebSocket`

### 客户端发送消息格式（JSON）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | `string` | 是 | 用户提问内容 |
| `source_filter` | `string` | 否 | 数据源过滤条件 |
| `session_id` | `string` | 否 | 会话 ID；不传则自动创建新会话 |

### 发送示例

```json
{
  "query": "什么是Docker？",
  "source_filter": null,
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

### 服务端响应消息类型

#### `start` — 开始响应

```json
{
  "type": "start",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

#### `token` — 逐 token 输出

```json
{
  "type": "token",
  "token": "Docker是一个开源的容器化平台...",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

#### `end` — 响应结束

```json
{
  "type": "end",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "is_complete": true,
  "processing_time": 0.35
}
```

#### `error` — 错误

```json
{
  "type": "error",
  "error": "错误描述信息"
}
```

### 响应字段汇总

| 字段 | 类型 | 出现时机 | 说明 |
|------|------|----------|------|
| `type` | `string` | 所有消息 | 消息类型：`start` / `token` / `end` / `error` |
| `session_id` | `string` | start/token/end | 会话 ID |
| `token` | `string` | token | 当前 token 文本 |
| `is_complete` | `boolean` | end | 是否完成 |
| `processing_time` | `float` | end | 处理耗时（秒） |
| `error` | `string` | error | 错误信息 |

### 交互流程

```
Client                          Server
  |                               |
  |--- WebSocket Connect -------->|
  |                               |
  |--- {query, session_id} ------>|
  |                               |
  |<--- {type: "start"} ----------|
  |                               |
  |<--- {type: "token", ...} -----|  (多次)
  |<--- {type: "token", ...} -----|
  |<--- {type: "token", ...} -----|
  |                               |
  |<--- {type: "end", ...} -------|
  |                               |
  |--- WebSocket Close ---------->|  (连接自动关闭)
```

> **注意**：每次问答完成后服务端会自动关闭连接，下次提问需重新建立 WebSocket 连接。

---

## 7. 健康检查

检查服务运行状态。

- **URL**：`/health`
- **Method**：`GET`

### 响应示例

```json
{
  "status": "healthy"
}
```

---

## 8. 获取数据源列表

获取系统支持的合法数据源列表。

- **URL**：`/api/sources`
- **Method**：`GET`

### 响应示例

```json
{
  "sources": ["source_a", "source_b", "source_c"]
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `sources` | `array<string>` | 合法数据源列表（由 `base.config` 配置） |

---

## 附录

### 内置知识库关键词

以下关键词在 BM25 搜索中可直接命中：

| 关键词 | 回答摘要 |
|--------|----------|
| `python` | Python 是一种解释型、面向对象、动态类型的高级编程语言 |
| `java` | Java 是一种广泛使用的面向对象编程语言，具有跨平台特性 |
| `mysql` | MySQL 是一个开源的关系型数据库管理系统 |
| `redis` | Redis 是一个开源的内存数据结构存储 |
| `docker` | Docker 是一个开源的容器化平台 |
| `linux` | Linux 是一个开源的类 Unix 操作系统内核 |
| `git` | Git 是一个分布式版本控制系统 |
| `spring` | Spring 是一个开源的 Java 企业级应用框架 |
| `大数据` | 大数据是指传统数据处理工具无法处理的大规模数据集合 |
| `测试` | 软件测试是在规定条件下对软件产品进行操作以发现缺陷的过程 |

### 支持的问候语

| 问候语 | 系统回复 |
|--------|----------|
| `你好` / `您好` / `hi` / `hello` | 你好！我是黑马程序员，专注于为学生答疑解惑，很高兴为你服务！ |
| `你是谁` / `您是谁` / `你叫什么` / `你的名字` | 我是黑马程序员，你的智能学习助手，致力于提供 IT 教育相关的解答！ |
| `在吗` / `在不在` / `有人吗` | 我在！我是黑马程序员，随时为你解答问题！ |
| `干嘛呢` / `你在干嘛` / `做什么` | 我正在待命，随时为你解答 IT 学习相关的问题！有什么我可以帮你的？ |

### CORS 配置

| 配置项 | 值 |
|--------|-----|
| `allow_origins` | `*`（允许所有来源） |
| `allow_credentials` | `true` |
| `allow_methods` | `*` |
| `allow_headers` | `*` |
