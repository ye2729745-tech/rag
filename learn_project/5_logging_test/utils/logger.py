#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: logger.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""
import logging
import os

def setup_logger(name, log_file='logs/app.log'):
    # 确保日志目录存在
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # 设置最低级别

    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # 创建文件处理器
    # todo 如果输出乱码，尝试改成 utf-8
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)

    # 定义日志格式
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(name)s - %(message)s')

    # 设置处理器格式
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # 添加处理器（避免重复添加）
    # todo 这里需要重点看一下。多次创建setup_logger的时候，避免添加重复handler，重复打印
    # todo 可以避免 全局的 logger 添加重复的 handler。
    if not logger.handlers:
        # todo 同时添加多个相同的handler，底层会自动去重
        print("所有的handlers 1:", logger.handlers)
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        print("所有的handlers 2:", logger.handlers)
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        print("所有的handlers 3:",logger.handlers)

    # 所有的handlers 1: []
    # 所有的handlers 2: [<StreamHandler <stderr> (INFO)>, <FileHandler D:\北京33期共享\3_代码\learn_project\5_logging_test\utils\logs\app.log (DEBUG)>]
    # 所有的handlers 3: [<StreamHandler <stderr> (INFO)>, <FileHandler D:\北京33期共享\3_代码\learn_project\5_logging_test\utils\logs\app.log (DEBUG)>]

    return logger

if __name__ == '__main__':
    # todo 多个文件调用一个setup_logger，如果没有if not logger.handlers，就会重复打印日志。
    setup_logger("MainApp1")
    setup_logger("MainApp1")
    logger = setup_logger("MainApp1")
    logger.info("启动")