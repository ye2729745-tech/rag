#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: config.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/20
描述: 
"""

import configparser
import os

class Config:
    """
    所有的配置项，通过configparser读取.ini文件，将其中的关于mysql和redis的配置取出来。
    """
    # todo 不要传 config_file = None
    def __init__(self, config_file = None):
        # 1. 实例化配置对象
        # 创建配置解析器，启用插值功能
        self.config = configparser.ConfigParser(interpolation=configparser.ExtendedInterpolation())

        # os.path.dirname 获取当前文件所在的目录
        # print("*"*80)
        # print(__file__)
        # print(os.path.dirname(__file__))
        # print(os.path.dirname(os.path.dirname(__file__)))
        # print("*"*80)

        # todo 在这里，通过 os.path.dirname(os.path.dirname(__file__)) 找到项目的根目录
        self.PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))

        # todo 打印下 self.log_file 看是不是斜杠有问题，logs/app.log 是错误的，改成 logs\app.log
        self.log_file = os.path.join(self.PROJECT_ROOT, r'logs\app.log')
        self.DATA_DIR = os.path.join(self.PROJECT_ROOT, r'rag_qa\data')
        self.MODELS_DIR = os.path.join(self.PROJECT_ROOT, r'rag_qa\models')
        self.EDU_DOCUMENT_LOADERS_DIR = os.path.join(self.PROJECT_ROOT, r'rag_qa\edu_document_loaders')
        if config_file is None:
            config_file = os.path.join(self.PROJECT_ROOT, 'config.ini')

        # todo 新增的分类模型相关的参数。
        # 预分类模型目录
        self.pre_classify_model_dir = os.path.join(self.MODELS_DIR, 'bert-base-chinese')
        # 训练好的模型的路径
        self.trained_classify_model_dir = os.path.join(self.MODELS_DIR, 'bert_query_classifier')
        # 训练数据的位置
        self.train_data_dir = os.path.join(self.PROJECT_ROOT, r'rag_qa\classify_data\model_generic_5000.json')


        # 2. 读取配置文件
        # todo 增加编码参数即可
        self.config.read(config_file, encoding='utf-8')

        # 3. 获取mysql和redis的配置项和日志路径
        self.MYSQL_HOST = self.config.get("mysql","host", fallback="127.0.0.1")
        self.MYSQL_PORT = self.config.getint("mysql","port", fallback=3306)
        self.MYSQL_USER = self.config.get("mysql","user", fallback="root")
        self.MYSQL_PASSWORD = self.config.get("mysql","password", fallback="")
        self.MYSQL_DATABASE = self.config.get("mysql","database", fallback="subjects_kg")

        # redis配置
        self.REDIS_HOST = self.config.get("redis","host", fallback="127.0.0.1")
        self.REDIS_PORT = self.config.getint("redis","port", fallback=6379)
        self.REDIS_PASSWORD = self.config.get("redis","password", fallback="")
        self.REDIS_DB = self.config.getint("redis","db", fallback=0)

        # Milvus 配置
        # Milvus 主机地址
        self.MILVUS_HOST = os.getenv('MILVUS_HOST', self.config.get('milvus', 'host', fallback='localhost'))
        # Milvus 端口
        self.MILVUS_PORT = os.getenv('MILVUS_PORT', self.config.get('milvus', 'port', fallback='19530'))
        # Milvus 数据库名
        self.MILVUS_DATABASE_NAME = os.getenv('MILVUS_DATABASE_NAME',
                                              self.config.get('milvus', 'database_name', fallback='itcast'))
        # Milvus 集合名
        self.MILVUS_COLLECTION_NAME = os.getenv('MILVUS_COLLECTION_NAME',
                                                self.config.get('milvus', 'collection_name', fallback='edurag_xian_1'))

        # LLM 配置
        # LLM 模型名
        self.LLM_MODEL = self.config.get('llm', 'model', fallback='qwen-plus')
        # DashScope API 密钥
        # self.DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY', self.config.get('llm', 'dashscope_api_key',
        self.DASHSCOPE_API_KEY = os.getenv('ANTHROPIC_AUTH_TOKEN', self.config.get('llm', 'dashscope_api_key',
                                                                                fallback='sk-b7314bb9c71a444293456ce5dcedf57e'))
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
        self.LOG_DIR = os.path.join(self.PROJECT_ROOT, 'logs')
        self.LOG_FILE = os.path.join(self.LOG_DIR, 'app.log')



# todo 如果找不到config可以导包时直接导入 from base.config import config  ，不要 from base.config import Config
config = Config()

if __name__ == '__main__':
    config = Config()
    # print(config.MYSQL_HOST)
    # print(config.MYSQL_PASSWORD)
    # print(config.MODELS_DIR)
    # print(config.log_file)
    # print(config.Milvus_HOST)
    print(config.pre_classify_model_dir)
    print(config.trained_classify_model_dir)
    print(config.train_data_dir)