#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: redis_client.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""
import redis
import json
from base import logger,Config

config = Config()

class RedisClient:
    """
    构建redis客户端，初始化连接，重写set 和 get方法。
    """
    def __init__(self):
        self.logger = logger
        self.client = redis.StrictRedis(
            host = config.REDIS_HOST,
            # 可以这样实现，也可以config = Config() 使用config.的方式
            # host = Config().REDIS_HOST,
            port = config.REDIS_PORT,
            password = config.REDIS_PASSWORD,
            db = config.REDIS_DB,
            # 输出的结果是否变为字符串，如果不设置为True，需要单独解析decode
            decode_responses = True
        )

    def set_data(self,key,value):
        self.client.set(key,json.dumps(value))
        self.logger.info(f"已保存数据: {key} - {value}")

    def get_data(self,key):
        data = self.client.get(key)
        value = json.loads(data) if data else None
        self.logger.info(f"已获取数据: {key} - {value}")
        return value

    def get_answer(self, query):
        try:
            answer = self.client.get(f"answer:{query}")
            if answer:
                self.logger.info(f"从 Redis 获取答案: {query}")
                return answer
            return None
        except redis.RedisError as e:
            self.logger.error(f"Redis 查询失败: {e}")
            return None


