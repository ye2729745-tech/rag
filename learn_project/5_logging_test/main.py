#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: main.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""

# from logging_test import demo01
#
# print("当前main下的名称：", __name__)
# demo01()
# 当前main下的名称： __main__
# 日志文件下的__name__: logging_test


from utils.logger import setup_logger

# 初始化日志记录器
logger = setup_logger("MainApp")

def process_data(data):
    logger.debug(f"开始处理数据: {data}")
    if not data:
        logger.error("数据为空，无法处理")
        return None
    logger.info("数据处理完成")
    # upper是字符串转大写的方法
    return data.upper()

def main():
    logger.info("程序启动")
    result = process_data("hello")
    if result:
        logger.info(f"处理结果: {result}")
    else:
        logger.warning("处理失败")
    logger.info("程序结束")

if __name__ == "__main__":
    # main()
    # main()
    setup_logger("MainApp1")
    logger = setup_logger("MainApp2")
    logger.info("启动")
    # 2026-08-20 11:18:13,136 - INFO - MainApp2 - 启动
