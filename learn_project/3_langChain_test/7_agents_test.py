#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 7_agents_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/17
描述: 
"""
import os


def demo01():
    """
    使用langchain构建agent，并且调用工具，完成用户的nlp相关的数学计算任务。
    :return:
    """
    from langchain_core.messages import HumanMessage
    from langchain_openai import ChatOpenAI
    from langgraph.checkpoint.memory import MemorySaver
    from langchain_community.agent_toolkits.load_tools import load_tools
    from langchain.agents import create_agent

    # 1. 构建模型
    model = ChatOpenAI(model_name="qwen-plus",
                       base_url=os.environ.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key=os.environ.get('ANTHROPIC_AUTH_TOKEN', "sk-xxxx"),
                       temperature=0.9)
    # 2. 构建记忆
    memory = MemorySaver()

    # 3. 构建工具
    tools = load_tools(["wikipedia","llm-math"], llm=model)

    # 4. 创建代理
    agents_executor = create_agent(model, tools, checkpointer = memory)

    # 5. 将用户输入给代理，输出
    for chunk in agents_executor.stream({"messages": [HumanMessage(content="请计算1+1")]},
                                        config={"configurable":{"thread_id":"abc"}}):
        print(chunk)
        print("*" * 80)


if __name__ == '__main__':
    demo01()

