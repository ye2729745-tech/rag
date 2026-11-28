#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: base.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""
import logging

# 构建日志记录器
logging.basicConfig(level=logging.INFO,format='%(asctime)s - %(levelname)s - %(name)s - %(message)s')
logger = logging.getLogger(__name__)

# 构建redis配置
class Config:
    # 如果你是本机的docker使用localhost没有问题，如果是虚拟机的docker，请使用虚拟机的ip 192.168.88.100
    REDIS_HOST = '127.0.0.1'
    # 默认是6379，不要用16379 用6379
    REDIS_PORT = 16379
    # 本机的docker是1234，虚拟机是123456
    REDIS_PASSWORD = 1234
    # 一般redis服务是16个数据库，0~15，不同的db可以存储不同的业务数据。
    REDIS_DB = 0
