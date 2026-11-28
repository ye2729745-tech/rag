#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: bm25_search.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/21
描述: 
"""
import json

# 标准的BM25算法
from rank_bm25 import BM25Okapi
import numpy as np
# jieba分词
from mysql_qa.utils.preprocess import preprocess_text
# 导入日志
from base.logger import logger

class BM25Search:
    """
    构建bm25算法，可以输入问题返回最相关的文档，还能缓存新问题与最相关问题的答案到redis，方便重复问题的调用缓存。
    """
    def __init__(self, redis_client, mysql_client):
        self.logger = logger
        self.redis_client = redis_client
        self.mysql_client = mysql_client
        self.bm25 = None
        self.questions = None
        self.original_questions = None
        # 构建bm25模型
        self._load_data()

    def _load_data(self):
        original_key = "qa_original_questions"
        tokenized_key = "qa_tokenized_questions"
        # 从redis中获取原始问题 和 分词问题
        self.original_questions = self.redis_client.get_data(original_key)
        self.tokenized_questions = self.redis_client.get_data(tokenized_key)

        # 如果缓存中没有原始问题或者没有分词问题，从mysql中获取原始问题
        if not self.original_questions or not self.tokenized_questions:
            # 读取mysql的所有问题
            self.original_questions = self.mysql_client.fetch_questions()
            # 分词
            self.tokenized_questions = [preprocess_text(q[0]) for q in self.original_questions]
            # 缓存到redis中
            self.redis_client.set_data(original_key, [q[0] for q in self.original_questions])
            self.redis_client.set_data(tokenized_key, self.tokenized_questions)

        # 如果有的话。
        self.questions = self.tokenized_questions
        # 构建bm25模型
        self.bm25 = BM25Okapi(self.questions)
        self.logger.info("BM25模型构建完成")


    def _softmax(self, scores):
        # 计算 Softmax 分数
        exp_scores = np.exp(scores - np.max(scores))
        # 返回归一化分数
        return exp_scores / exp_scores.sum()

    def search(self, query, threshold=0.85):
        """
        实现query最相关的文档返回
        :param query:
        :param threshold:
        :return:
        """
        # 1. 输入校验
        if not query or not isinstance(query, str):
            return None, False

        # 2. 精确匹配
        cached_answer = self.redis_client.get_answer(query)
        # 3. 如果有缓存，直接返回
        if cached_answer:
            self.logger.info(f"从缓存中获取答案: {query}")
            return cached_answer, False  # 不查询rag

        # 4. 如果没有，走bm25
        # 分词查询
        query_tokens = preprocess_text(query)
        # 计算 BM25 分数
        scores = self.bm25.get_scores(query_tokens)
        # 计算 Softmax 分数
        softmax_scores = self._softmax(scores)
        # 获取最高分索引
        best_idx = softmax_scores.argmax()
        # 获取最高分
        best_score = softmax_scores[best_idx]

        # 5. 判断最相关文档的得分概率是否大于阈值
        if best_score >= threshold:
            # 获取原始的问题
            original_question = self.original_questions[best_idx]
            # redis中做检索
            result = self.redis_client.get_answer(original_question)
            # 如果有缓存，返回缓存的答案，如果没有就走mysql查询。
            if result:
                answer = result
            else:
                answer = self.mysql_client.fetch_answer(original_question)

            if answer:
                # 缓存答案，不走rag
                # self.redis_client.set_data(f"answer:{query}", answer)
                # todo 如果缓存时不是utf-8的编码，这里给他直接设置。不要用set_data了。
                self.redis_client.client.set(f"answer:{query}", answer)
                return answer, False

        # 没有相关问题，走rag
        return None,True

if __name__ == '__main__':
    from mysql_qa.db.mysql_client import MysqlClient
    from mysql_qa.cache.redis_client import RedisClient

    bm25 = BM25Search(RedisClient(), MysqlClient())
    # print(bm25.search("用上下文管理器实现函数运行时间的计算?", threshold=0.85))
    # print(bm25.search("这是一个测试文本，用来测试分词效果。", threshold=0.85))
    aaa = bm25.search("老师，有可以恢复移动硬盘数据的方法吗？", threshold=0.85)
    print(aaa)
    # print(aaa[0])
    # print(json.loads(aaa[0]))

