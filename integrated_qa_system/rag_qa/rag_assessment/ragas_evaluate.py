#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: ragas_evaluate.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/27
描述: 
"""
import json

# 导包
from langchain_openai import ChatOpenAI
from base.config import config
from base.logger import logger
from langchain_ollama import OllamaEmbeddings
from ragas import evaluate
from ragas.metrics import (
    faithfulness,        # 忠实度
    answer_relevancy,    # 答案相关性
    context_precision,   # 上下文精确度
    context_recall,      # 上下文召回率
    ContextRelevance     # 上下文相关性。
)
# todo 如果找不到 ContextRelevance 将，ragas版本从0.26提升到0.3.0版本
#  如果不想看 context_relevance 的结果，可以忽略
import pandas as pd
from datasets import Dataset

# 1. 加载数据集
with open("rag_evaluate_data_small.json","r",encoding='utf-8') as f:
    data = json.load(f)

# 2. 将数据集转换成ragas的数据集
evaluate_data = {
    "question":[item["question"] for item in data],
    "contexts":[item["context"] for item in data],
    "answer":[item["answer"] for item in data],
    "ground_truth":[item["ground_truth"] for item in data]
}
dataset = Dataset.from_dict(evaluate_data)
print(dataset)

# 3. 准备模型，大模型和embedding模型
llm = ChatOpenAI(
    api_key = config.DASHSCOPE_API_KEY,
    base_url = config.DASHSCOPE_BASE_URL,
    model_name = config.LLM_MODEL,
    temperature = 0.0
)
print(llm)
# todo 尽量使用ollama模型，其他方式可能会有错误
embedding = OllamaEmbeddings(model = "mxbai-embed-large")


# 4. 评估
result = evaluate(
    dataset = dataset,
    metrics= [
        faithfulness,        # 忠实度
        answer_relevancy,    # 答案相关性
        context_precision,   # 上下文精确度
        context_recall,      # 上下文召回率
        ContextRelevance()   # 上下文相关性。
    ],
    llm = llm,
    embeddings = embedding
)

# 5. 打印和存储
print("RAGAS的评估结果：")
print(result)
result.to_pandas().to_excel("ragas_evaluation_results.xlsx", index = False)

