#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: config.py
作者: ZZS
项目: 3_代码
创建日期: 2026/7/11
描述: 
"""
# 导入配置解析库
import configparser
# 导入路径操作库
import os

class Config:
    # 初始化配置，加载 config.ini 文件
    def __init__(self, config_file=None):
        # 创建配置解析器，启用插值功能
        # configparser： Python 标准库，专门解析 .ini 配置文件（分段键值配置文件）
        print(configparser.ExtendedInterpolation())
        self.config = configparser.ConfigParser(interpolation=configparser.ExtendedInterpolation())
        # 如果没有提供配置文件路径，则使用默认路径

        self.PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))

        print("当前文件",__file__)
        print(os.path.dirname(__file__))
        print(self.PROJECT_ROOT)
        print(os.path.join(self.PROJECT_ROOT, 'logs'))

        self.LOG_DIR = os.path.join(self.PROJECT_ROOT, 'logs')

        # self.DATA_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa/data')
        # self.MODELS_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa/models')
        # self.EDU_DOCUMENT_LOADERS_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa/edu_document_loaders')
        # todo 需要更改下斜杠
        self.DATA_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa\data')
        self.MODELS_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa\models')
        self.EDU_DOCUMENT_LOADERS_DIR = os.path.join(self.PROJECT_ROOT, 'rag_qa\edu_document_loaders')
        print(self.DATA_DIR)
        print(self.MODELS_DIR)
        print(self.EDU_DOCUMENT_LOADERS_DIR)


        if config_file is None:
            # config_file = os.path.join(self.PROJECT_ROOT, '../config.ini')
            config_file = os.path.join(self.PROJECT_ROOT, 'config.ini')
            print("配置文件：",config_file)
        # 读取配置文件
        # todo 添加, encoding='utf-8'
        # 如果报错：UnicodeDecodeError: 'gbk' codec can't decode byte 0x9f in position 345: illegal multibyte sequence
        self.config.read(config_file, encoding='utf-8')

        # MySQL 配置
        # MySQL 主机地址
        self.MYSQL_HOST = os.getenv('MYSQL_HOST', self.config.get('mysql', 'host', fallback='localhost'))
        # MySQL 用户名
        self.MYSQL_USER = os.getenv('MYSQL_USER', self.config.get('mysql', 'user', fallback='edu_rag'))
        # MySQL 密码
        self.MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', self.config.get('mysql', 'password', fallback='123456'))
        # MySQL 数据库名
        self.MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', self.config.get('mysql', 'database', fallback='subjects_kg'))

        # Redis 配置
        # Redis 主机地址
        self.REDIS_HOST = os.getenv('REDIS_HOST', self.config.get('redis', 'host', fallback='localhost'))
        # Redis 端口
        self.REDIS_PORT = int(os.getenv('REDIS_PORT', self.config.get('redis', 'port', fallback=6379)))
        # Redis 密码
        self.REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', self.config.get('redis', 'password', fallback='1234'))
        # Redis 数据库编号
        self.REDIS_DB = int(os.getenv('REDIS_DB', self.config.get('redis', 'db', fallback=0)))

        # Milvus 配置
        # Milvus 主机地址
        self.MILVUS_HOST = os.getenv('MILVUS_HOST', self.config.get('milvus', 'host', fallback='localhost'))
        # Milvus 端口
        self.MILVUS_PORT = os.getenv('MILVUS_PORT', self.config.get('milvus', 'port', fallback='19530'))
        # Milvus 数据库名
        self.MILVUS_DATABASE_NAME = os.getenv('MILVUS_DATABASE_NAME', self.config.get('milvus', 'database_name', fallback='itcast'))
        # Milvus 集合名
        self.MILVUS_COLLECTION_NAME = os.getenv('MILVUS_COLLECTION_NAME', self.config.get('milvus', 'collection_name', fallback='edurag'))

        # LLM 配置
        # LLM 模型名
        # DashScope（中文名叫「灵积」）属于阿里巴巴集团，归属阿里云，底层模型由阿里达摩院（通义实验室）研发。
        self.LLM_MODEL = self.config.get('llm', 'model', fallback='qwen-plus')
        # DashScope API 密钥
        self.DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY', self.config.get('llm', 'dashscope_api_key', fallback='sk-b7314bb9c71a444dcedf57e'))
        # DashScope API 地址
        self.DASHSCOPE_BASE_URL = self.config.get('llm', 'dashscope_base_url',
                                                  fallback='https://dashscope.aliyuncs.com/compatible-mode/v1')

        # 检索参数
        # 父块大小
        self.PARENT_CHUNK_SIZE = self.config.getint('retrieval', 'parent_chunk_size', fallback=1200)
        # 子块大小
        self.CHILD_CHUNK_SIZE = self.config.getint('retrieval', 'child_chunk_size', fallback=300)
        # 块重叠大小
        self.CHUNK_OVERLAP = self.config.getint('retrieval', 'chunk_overlap', fallback=50)
        # 检索返回数量
        self.RETRIEVAL_K = self.config.getint('retrieval', 'retrieval_k', fallback=5)
        # 最终候选数量
        self.CANDIDATE_M = self.config.getint('retrieval', 'candidate_m', fallback=2)

        # 应用配置
        # 有效来源列表
        self.VALID_SOURCES = eval(
            self.config.get('app', 'valid_sources', fallback='["ai", "java", "test", "ops", "bigdata"]'))
        # 客服电话
        self.CUSTOMER_SERVICE_PHONE = self.config.get('app', 'customer_service_phone', fallback='12345678')

        # 日志文件路径
        self.LOG_FILE = os.path.join(self.LOG_DIR, 'app.log')
        print("日志文件路径:", self.LOG_FILE)
        # 路径配置


config = Config()

# if __name__ == '__main__':
#     conf = Config()
#     print(conf.MYSQL_USER)
    # print(conf.DASHSCOPE_API_KEY)


