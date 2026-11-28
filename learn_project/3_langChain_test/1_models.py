#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 1_models.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/14
描述: 
"""
from openai import base_url
import os

def demo01():
    """
    使用langchain_openai的方式调用模型
    :return:
    """
    from langchain_openai import ChatOpenAI
    # temperature 如果是提取内容、分类、摘要，temperature=0.5以下，创作、文案、广告词、找灵感，temperature=0.5以上
    # openai_api_key 如果环境变量中设置了key，就使用环境变量中的key，否则使用代码中的key："sk-xxxx"，需要改成自己的。
    model = ChatOpenAI(model_name="qwen-plus",
                       base_url =os.environ.get('base_url','https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key = os.environ.get('ANTHROPIC_AUTH_TOKEN',"sk-xxxx"),
                       temperature=0.9)

    response = model.invoke("你是谁，能干什么")
    print( response)
    print(response.content)

def demo02():
    """
    使用ollama的方式调用模型
    :return:
    """
    from langchain_ollama import OllamaLLM
    model = OllamaLLM(model="qwen2.5:1.5b")
    response = model.invoke("你是谁，能干什么")
    print( response)

def demo03():
    """
    使用langchain 调用chat model
    :return:
    """
    from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
    # from langchain_ollama import OllamaLLM
    # 使用ollama 输出的格式是str，因为ollama源码做了转换。
    # model = OllamaLLM(model="qwen2.5:7b")

    from langchain_openai import ChatOpenAI
    # 使用ChatOpenAI 输出的是 AIMessage
    model = ChatOpenAI(model_name="qwen-plus",
                       base_url=os.environ.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key=os.environ.get('ANTHROPIC_AUTH_TOKEN', "sk-xxxx"),
                       temperature=0.9)
    messages = [
        SystemMessage(content="你是一个起名专家，擅长根据描述生成姓名"),
        HumanMessage(content="我姓王，擅长selling，请帮我起一个 selling 的名字"),
        AIMessage(content="王伟"),
        HumanMessage(content="我姓王，擅长music，请帮我起一个music的名字"),
        AIMessage(content="王伟"),
        HumanMessage(content="我姓王，擅长sport，请帮我起一个sport的名字"),
        AIMessage(content="王伟"),
        HumanMessage(content="我姓王，擅长game，请帮我起一个game的名字"),
        AIMessage(content="王伟"),
        HumanMessage(content="我姓王，擅长program，请帮我起一个program的名字"),
    ]
    response = model.invoke(messages)
    print( response)
    print(type(response))

def demo04():
    """
    使用langchain调用embedding模型
    :return:
    """
    from langchain_ollama import OllamaEmbeddings
    model = OllamaEmbeddings(model="mxbai-embed-large",temperature=0.9)
    response = model.embed_query("你好")
    # print(response)
    # print(len(response))

    response = model.embed_documents(["你好", "世界"])
    print(response)
    print(len(response))
    print(len(response[0]))

if __name__ == '__main__':
    # 通用模型调用
    # demo01()
    # demo02()
    # 对话模型的调用
    # demo03()
    # embedding模型的调用
    demo04()