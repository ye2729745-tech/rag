#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: main.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""
import sys

from redis_client import RedisClient
from base import logger

if __name__ == '__main__':


    # 1 创建redis客户端
    redis_client = RedisClient()
    # 删除所有数据flushdb删除某个库，flushall删除所有库
    # todo 开发环境可以使用。测试环境需要和其他开发、测试通知到了在用。生产环境禁用。
    # redis_client.client.flushdb()
    # redis_client.client.flushall()
    # sys.exit(11111)
    # 2 存储kv对
    # todo 通过 冒号 分割key，可以在可视化客户端形成文件夹类型的树结构
    # todo 可以通过冒号前缀区分不同的业务场景。

    k = "user:1"
    v = {"name": "Alice", "age": 25}
    redis_client.set_data(k, v)

    k = "user:2"
    v = {"name": "Alex", "age": 45}
    redis_client.set_data(k, v)

    k = "user:3"
    v = {"name": "Xiaoming", "age": 18}
    redis_client.set_data(k, v)

    k = "order:1"
    v = {"name": "Phone", "num": 3}
    redis_client.set_data(k, v)

    k = "order:2"
    v = {"name": "notebook", "age": 2}
    redis_client.set_data(k, v)

    k = "order:3"
    v = {"name": "banana", "age": 999}
    redis_client.set_data(k, v)


    # 3 获取key下的value
    value = redis_client.get_data("user:1")
    print(value)
    print(type(value))
    # {'name': 'Alice', 'age': 25}


    # 4 使用get_answer查询是否有某个key
