#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: rag_system.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/26
描述: 
"""
# 导包
from rag_qa.core.prompts import RAGPrompts
from rag_qa.core.query_classifier import QueryClassifier
from rag_qa.core.strategy_selector import StrategySelector
from base.config import config
from base.logger import logger


"""
1. 通过此类，接收用户问题，
2. 对用户问题进行查询分类
3. 对于通用问题，直接使用大模型回答。
4. 对于专业咨询，先进行策略选择
5. 对每一种策略，使用大模型进行问题的改写
6. 同时用改写后的问题查询向量库
7. 将相关的文档做一个合并
8. 和用户问题一起构建提示词模板
9. 丢给大模型生成并返回
"""

class RAGSystem:
    """
    接收用户问题，返回答案
    """
    def __init__(self, vector_store, llm):
        logger.info("初始化RAG系统")
        self.vector_store = vector_store
        self.llm = llm
        self.query_classifier = QueryClassifier()
        self.strategy_selector = StrategySelector()
        self.prompts = RAGPrompts.rag_prompt()
        logger.info("初始化完成")

    def _retrieve_with_hyde(self,query):
        """
        假设问题检索
        :return:
        """
        # 1. 先用大模型对问题生成假设答案
        logger.info("假设问题检索")
        hyde_prompt = RAGPrompts.hyde_prompt()
        hyde_answer = self.llm(hyde_prompt.format(query=query)).strip()
        # 2. 用假设答案做混合检索
        chunks = self.vector_store.hybrid_search_with_rerank(query=hyde_answer)
        logger.info(f"假设问题检索完成，数量: {len(chunks)}")
        return chunks

    def _retrieve_with_subqueries(self,query):
        """
        子查询检索
        :return:
        """
        # 1. 先用大模型对问题生成多个子问题
        logger.info("问题生成多个子问题")
        subquery_prompt = RAGPrompts.subquery_prompt()
        subquery_answer = self.llm(subquery_prompt.format(query=query)).strip()
        subquerys = [q.strip() for q in subquery_answer.split("\n")]

        # 2. 对每一个子问题进行混合检索
        logger.info("子查询检索")
        all_docs = []
        for subquery in subquerys:
            chunks = self.vector_store.hybrid_search_with_rerank(query=subquery)
            logger.info(f"子查询检索完成，数量: {len(chunks)}")
            all_docs.extend(chunks)

        # 3. 合并去重
        logger.info("合并去重")
        # todo 这里返回字符串有问题，可以把 doc.page_content 改成 doc
        all_docs_set = {doc for doc in all_docs}
        all_docs_list = list(all_docs_set)

        return all_docs_list


    def _retrieve_with_backtracking(self,query):
        """
        回溯问题检索
        :return:
        """
        # 1. 先用大模型对问题简化
        logger.info("回溯问题检索")
        backtracking_prompt = RAGPrompts.backtracking_prompt()
        backtracking_answer = self.llm(backtracking_prompt.format(query=query)).strip()
        # 2. 用简化后的问题做混合检索
        chunks = self.vector_store.hybrid_search_with_rerank(query=backtracking_answer)
        logger.info(f"回溯问题检索完成，数量: {len(chunks)}")
        return chunks


    def retrieve_and_merge(self,query,source_filter=None,strategy=None):
        """
        不同策略的处理，改写问题、混合检索
        :param query:
        :param source_filter:
        :return:
        """
        # 判断下有没有策略，没有的话，跑一边策略选择
        if not strategy:
            strategy = self.strategy_selector.select_strategy(query)

        # 初始化要返回的结果的列表
        if strategy == "回溯问题检索":
            ranked_sub_chunks = self._retrieve_with_backtracking(query)
        elif strategy == "假设问题检索":
            ranked_sub_chunks = self._retrieve_with_hyde(query)
        elif strategy == "子查询检索":
            ranked_sub_chunks = self._retrieve_with_subqueries(query)
        else: # 直接检索
            logger.info("直接检索")
            ranked_sub_chunks = self.vector_store.hybrid_search_with_rerank(query=query,source_filter=source_filter)

        # 返回列表做个截断
        final_chunks = ranked_sub_chunks[:config.CANDIDATE_M]

        return final_chunks

    def generate_answer(self, query, source_filter=None):
        """
        主流程
        :param query:
        :param source_filter:
        :return:
        """
        logger.info(f"接收用户问题: {query}")
        query_category = self.query_classifier.predict_category(query)

        # 处理通用知识
        if query_category == "通用知识":
            logger.info("处理通用知识")
            prompt_input = self.prompts.format(context="", question=query, phone=config.CUSTOMER_SERVICE_PHONE)
            logger.info(f"处理通用知识完成: {prompt_input}")
            return self.llm(prompt_input)

        # 处理专业咨询
        logger.info("处理专业咨询")
        strategy = self.strategy_selector.select_strategy(query)
        # 不同的策略处理
        logger.info(f"使用策略: {strategy}")
        context_docs = self.retrieve_and_merge(query, source_filter, strategy)
        # 文档进行合并
        logger.info(f"文档合并完成: {len(context_docs)}")
        context = "\n\n".join([doc.page_content for doc in context_docs])
        # 构建提示词模板
        logger.info("构建提示词模板")
        prompt_input = self.prompts.format(context=context, question=query, phone=config.CUSTOMER_SERVICE_PHONE)
        # 给到大模型生成
        logger.info(f"给到大模型生成: {prompt_input}")
        return self.llm(prompt_input)


if __name__ == '__main__':
    from rag_qa.core.vector_store import VectorStore
    vector_store = VectorStore()

    from openai import OpenAI  # 使用 OpenAI 接口
    def llm(prompt):
        client = OpenAI(api_key=config.DASHSCOPE_API_KEY,
                        base_url=config.DASHSCOPE_BASE_URL)
        completion = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "system", "content": "你是一个有用的助手."},
                {"role": "user", "content": prompt},
            ]
            # 可以添加 temperature 等参数
        )
        if completion.choices and completion.choices[0].message:
            return completion.choices[0].message.content
        return "什么都没有返回"

    rag_system = RAGSystem(vector_store,llm)
    print(rag_system.generate_answer("ai课程有什么内容？"))







