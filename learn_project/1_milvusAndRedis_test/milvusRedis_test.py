#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: milvusRedis_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/14
描述: 
"""

from pymilvus import connections, utility

# 连接到 Milvus
connections.connect(host="localhost", port="19530")
# 检查版本
print(f"Milvus version: {utility.get_server_version()}")
# Milvus version: v2.4.4

import redis

# 连接到 Redis
# 我这里因为改过了端口号所以是16379，你自己尝试使用6379
# decode_responses=True 代表的是读取到的数据会自动解码成字符串
# client = redis.Redis(host="localhost", port=16379, password='1234', decode_responses=True)
client = redis.Redis(host="localhost", port=16379, password='1234', decode_responses=False)

# 测试读写
client.set("test_key", "Hello, Redis!")
value = client.get("test_key")
print(f"Redis value: {value}")
print(value.decode())  # Hello, Redis!
# decode_responses=True   Redis value: Hello, Redis!
# decode_responses=False  Redis value: b'Hello, Redis!'