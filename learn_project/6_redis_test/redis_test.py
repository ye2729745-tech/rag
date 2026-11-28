#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: redis_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""

import redis
from base import logger,Config
config = Config()

# 1. 构建客户端
client = redis.StrictRedis(
            host = config.REDIS_HOST,
            # 可以这样实现，也可以config = Config() 使用config.的方式
            # host = Config().REDIS_HOST,
            port = config.REDIS_PORT,
            password = config.REDIS_PASSWORD,
            db = config.REDIS_DB,
            # 输出的结果是否变为字符串，如果不设置为True，需要单独解析decode
            decode_responses = True
        )


# 2. 设置一个列表。元数[1,2,3,4,5], 单独存入一个666
# for i in [1,2,3,4,5]:
#     client.lpush('list_test',i)
#
# client.lpush('list_test',666)
# client.rpush('list_test',666)

# 3. 设置一个集合，多次存入看效果。
# client.sadd('set_test',1,2,3,4,5)

# 4. 倒计时 ttl
# client.set('countdown',"die")
# 参数是秒。
# client.expire('countdown',10)
# 比如30天免登录，不要算出来。
# client.expire('countdown',30*24*60*60)

res = client.get('countdown')
print(res)



