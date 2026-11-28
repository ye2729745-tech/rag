#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: mysql_client.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/21
描述: 
"""
import pymysql
import pandas as pd
from base.config import Config,config
from base.logger import logger
from mysql_qa.cache.redis_client import RedisClient


# config = Config()
# print("密码",config.MYSQL_PASSWORD)
class MysqlClient:
    """
    创建mysql客户端，并实现以下方法：
    1. 创建mysql链接，并创建游标。
    2. 创建存储问答对的表
    3. 读取csv问答对文件存储到mysql中
    4. 从表中拿到所有的问题。
    5. 根据问题获取答案。
    6. 数据库连接关闭。
    """

    def __init__(self):
        self.logger = logger

        try:
            self.connection = pymysql.connect(
                # 地址、端口、用户名、密码、数据库名
                host = config.MYSQL_HOST,
                port = config.MYSQL_PORT,
                user = config.MYSQL_USER,
                password = config.MYSQL_PASSWORD,
                database = config.MYSQL_DATABASE
            )

            # 创建游标
            self.cursor = self.connection.cursor()
            self.logger.info("成功连接mysql数据库")
        except pymysql.MySQLError as e:
            self.logger.error("连接mysql数据库失败")
            self.logger.error(e)
            # pass

    def create_table(self):
        # todo 如果没有库，需要手动建库。create database subjects_kg;
        sql = '''
        CREATE TABLE IF NOT EXISTS jpkb (
            id INT AUTO_INCREMENT PRIMARY KEY,
            subject_name VARCHAR(20),
            question VARCHAR(1000),
            answer VARCHAR(1000))
        '''

        try:
            self.cursor.execute(sql)
            self.connection.commit()
            self.logger.info("成功创建jpkb表")
        except pymysql.MySQLError as e:
            self.logger.error("创建jpkb表失败")
            self.logger.error(e)
            raise

    def insert_data(self,csv_path):
        """
        使用pandas读取文件然后写入mysql表中
        :param csv_path:
        :return:
        """
        client = RedisClient()
        try:
            data = pd.read_csv(csv_path)
            for _, row in data.iterrows():
                insert_query = "INSERT INTO jpkb (subject_name, question, answer) VALUES (%s, %s, %s)"
                self.cursor.execute(insert_query, (row['学科名称'], row['问题'], row['答案']))
                # todo 初始化的时候缓存所有问题和答案到redis中。
                client.client.set(f"answer:{row['问题']}", row['答案'])
            self.connection.commit()
            self.logger.info("成功插入数据")
        except Exception as e:
            self.logger.error("插入数据失败")
            self.connection.rollback()
            raise

    def fetch_questions(self):
        """
        拿到mysql表中所有的问题
        :return:
        """
        try:
            query_sql = "select question from jpkb limit 10000"
            self.cursor.execute(query_sql)
            questions = self.cursor.fetchall()
            self.logger.info("成功拿到所有问题")

        except Exception as e:
            self.logger.error("获取所有问题失败")
            return []

        return questions

    def fetch_answer(self,question):
        """
        根据问题获取答案
        :param query:
        :return:
        """
        try:
            query_sql = "select answer from jpkb where question = %s"
            self.cursor.execute(query_sql, (question,))
            res = self.cursor.fetchone()
            self.logger.info(f"成功拿到答案: {question}")
            return res[0] if res else None
        except Exception as e:
            self.logger.error(f"获取答案失败: {question}")
            return None

    def close(self):
        """
        关闭数据库连接
        :return:
        """
        try:
            self.connection.close()
            self.logger.info("成功关闭数据库连接")
        except Exception as e:
            self.logger.error("关闭数据库连接失败")


if __name__ == '__main__':
    mysql_client = MysqlClient()
    # print(mysql_client)
    # mysql_client.create_table()
    # mysql_client.insert_data(r"D:\北京33期共享\3_代码\integrated_qa_system\data\JP学科知识问答.csv")
    # res = mysql_client.fetch_questions()
    # print(len(res))
    # res = mysql_client.fetch_answer("用上下文管理器实现函数运行时间的计算?")
    # print(res)
    # mysql_client.close()