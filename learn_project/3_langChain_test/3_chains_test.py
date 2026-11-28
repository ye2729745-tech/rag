#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 3_chains_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/15
描述: 
"""

def demo01():
    """
    使用Langchain构建提示词、创建模型，使用 | 链接提示词和模型，生成。
    :return:
    """
    from langchain_core.prompts import PromptTemplate
    from langchain_ollama import OllamaLLM

    # 定义模板
    template = "我的邻居姓{lastname}，他生了个儿子，给他儿子起个名字"

    prompt = PromptTemplate(
        input_variables=["lastname"],
        template=template)

    # 实例化模型
    llm = OllamaLLM(model="qwen2.5:7b")

    # 构建链
    # todo 核心点就是 | 链
    chain = prompt | llm

    # 调用链的方式
    response = chain.invoke({"lastname": "王"})
    print(response)

def demo02():
    """
    使用Langchain实现两个链，第一个链的输出作为第二个链的输入，最终根据提示词生成。
    :return:
    """
    from langchain_core.prompts import PromptTemplate
    from langchain_ollama import OllamaLLM

    # 定义模板
    template = "我的邻居姓{lastname}，他生了个儿子，给他儿子起个名字"

    prompt = PromptTemplate(
        input_variables=["lastname"],
        template=template)

    # 实例化模型
    llm = OllamaLLM(model="qwen2.5:7b")

    # 构建链
    # todo 核心点就是 | 链
    first_chain = prompt | llm

    # 第二个链的提示词模板
    prompt = PromptTemplate(
        input_variables=["child_name"],
        template="邻居的儿子名字叫{child_name}，给他起一个小名")

    # 第二个链构建完成
    second_chain = prompt | llm

    # 将两个链链接起来
    # todo 核心点就是两个链可以连接起来，第一个链的结果是第二个链的输入
    chain = first_chain | second_chain

    # 调用链做最终的输出
    response = chain.invoke({"lastname": "王"})
    print(response)


if __name__ == '__main__':
    # demo01()
    demo02()