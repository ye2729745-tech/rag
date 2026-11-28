#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: logging_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""
import logging

def demo01():
    """
    演示日志输出以及级别
    :return:
    """
    # 设置了日志的输出级别为INFO，只有大于INFO级别的日志才会被输出
    logging.basicConfig(level=logging.INFO)

    print("日志文件下的__name__:",__name__)
    # 构建日志的记录器
    logger = logging.getLogger("Example1")

    # 打印不同日志级别的日志
    logger.debug("This is a debug log")
    logger.info("This is a info log")
    logger.warning("This is a warning log")
    logger.error("This is a error log")
    logger.critical("This is a critical log")

def demo02():
    """
    日志的格式定义并输出
    :return:
    """
    # 1 日志的配置
    # todo 全量的日志格式配置 点击 basicConfig 找到 class Formatter(object)
    logging.basicConfig(
        level=logging.DEBUG,
        # format="%(asctime)s - %(levelname)s - %(message)s",
        format="%(asctime)s - %(levelname)s - %(filename)s - %(pathname)s - %(message)s",
    )

    # 2 构建日志的记录器
    logger = logging.getLogger("Example2")

    # 3 输出不同级别的日志
    logger.debug("这是debug日志")
    logger.info("这是info日志")
    logger.warning("这是warning日志")
    logger.error("这是error日志")
    logger.critical("这是critical日志")

    # 2026-08-20 09:55:29,221 - DEBUG - 这是debug日志
    # 2026-08-20 09:55:29,221 - INFO - 这是info日志
    # 2026-08-20 09:55:29,221 - WARNING - 这是warning日志
    # 2026-08-20 09:55:29,221 - ERROR - 这是error日志
    # 2026-08-20 09:55:29,221 - CRITICAL - 这是critical日志

def demo03():
    """
    存储日志到文件中
    :return:
    """
    # 1 日志的配置
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(filename)s - %(pathname)s - %(message)s",
        # 使用log结尾，一目了然，在做文件检索的时候也能通过 *.log的方式匹配到。
        filename="aap.log",
        # a 追加模式，w 覆盖模式
        # filemode="w",
        filemode="a",
        # 如果输出的日志是乱码，尝试将编码格式为 utf-8
        encoding="utf-8",
    )

    # 2 构建日志的记录器
    logger = logging.getLogger("Example3")

    # 3 输出不同级别的日志
    logger.debug("这是debug日志-4")
    logger.info("这是info日志-5")
    logger.warning("这是warning日志-6")

def demo04():
    """
    构建日志记录器，
    创建不同的handler，可以输出到控制台，还可以输出到文件的两个处理器。
    把hander放入记录器，输出日志。
    :return:
    """
    # 1. 创建日志记录器logger，设置日志级别
    logger = logging.getLogger("Example4")
    logger.setLevel(logging.DEBUG)

    # 2. 创建两个handler处理器
    console_handler = logging.StreamHandler()
    file_handler = logging.FileHandler("app1.log", mode="a", encoding="utf-8")

    # 3. 分别设置两个处理器的日志级别
    console_handler.setLevel(level=logging.INFO)
    file_handler.setLevel(level=logging.DEBUG)

    # 4. 分别设置两个处理器的日志格式
    console_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(filename)s - %(message)s"))
    file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(filename)s - %(pathname)s- %(message)s"))

    # 5. 将两个处理器添加到日志记录器中
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    # 6. 输出日志测试
    logger.debug("这是debug日志")
    logger.info("这是info日志")
    logger.warning("这是warning日志")
    logger.error("这是error日志")
    logger.critical("这是critical日志")


if __name__ == '__main__':
    # demo01()
    # demo02()
    # demo03()
    demo04()