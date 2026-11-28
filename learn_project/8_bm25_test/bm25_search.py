#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: bm25_search.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/21
描述: 
"""
import jieba
from rank_bm25 import BM25L
class BM25Search:
    """
    构建bm25l的模型，同时实现query方法，可以返回和查询文档最相关的文档和得分。
    """
    def __init__(self, documents):
        self.documents = documents
        # 1. 传入的documents分词
        self.tokenized_docs =[jieba.lcut(doc) for doc in self.documents]
        print(self.tokenized_docs)
        # 2. 构建bm25模型
        self.bm25 = BM25L(self.tokenized_docs)
    def search(self,query):
        """
        使用bm25给出query最相关的doc和得分
        :param query:
        :return:
        """
        # 3. query分词
        query = jieba.lcut(query)
        # 4. 从bm25中获取得分列表
        scores = self.bm25.get_scores(query)
        print("scores: ", scores)
        # 5. 通过得分列表拿到最高得分的索引，然后拿到对应的doc
        index = scores.argmax()
        print("最高得分的index: ", index)
        best_score = scores[index]
        # best_score = max(scores)  # 直接max也可以拿到。
        print("最高得分: ", best_score)
        best_doc = self.documents[index]
        print("最相关的doc: ", best_doc)
        return best_doc, best_score
if __name__ == '__main__':
    bm25 = BM25Search(["我喜欢编程", "编程很有趣"])  # "他不喜欢编程"
    bm25.search("他喜欢编程")
