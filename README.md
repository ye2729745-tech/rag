# rag

检索增强生成（Retrieval-Augmented Generation）项目。

> 本文件为初始化占位内容，请按实际项目情况补充。

## 环境要求

- Python 3.10+
- Git

## 快速开始

```bash
git clone git@github.com:ye2729745-tech/rag.git
cd rag
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # macOS / Linux
pip install -r requirements.txt
```

## 项目结构

```
rag/
├── src/        # 核心代码
├── data/       # 本地数据（不入库）
└── tests/      # 测试
```

## 说明

- SSH 连接 GitHub 依赖本机代理（`~/.ssh/config` 中的 `ProxyCommand`），代理未启动时 `git push` 会超时。
