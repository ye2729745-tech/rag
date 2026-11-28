#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 5_memory_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/15
描述: 
"""
import os


def demo01():
    """
    使用Langchain中的 ChatMessageHistory，模拟ai和human消息，将消息存入。
    还可以转成字典。
    还可以将消息存储到文件中。
    还可以将消息从文件读取出来。
    :return:
    """
    from langchain_community.chat_message_histories import ChatMessageHistory
    from langchain_core.messages import messages_to_dict, messages_from_dict
    import json

    # 1.创建一个ChatMessageHistory对象，用来存储对话信息
    history = ChatMessageHistory()
    # 添加用户消息
    history.add_user_message("在吗？")
    # 添加大模型消息
    history.add_ai_message("在")
    # 打印所有消息
    print(f'history.messages-->{history.messages}')

    # 2.可以将history.messages中的信息保存到字典中，然后保存到数据库或者文件中，方便后续读取
    # 2.1 messages_to_dict()方法将history.messages中的信息转换成字典
    dicts = messages_to_dict(history.messages)
    print(f'dicts-->{dicts}')
    # 2.2 这里将dicts保存到文件中
    with open('history.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(dicts, indent=2, ensure_ascii=False))

    # 3.从文件中读取出字典，然后将字典转换成消息
    # 3.1 读取文件
    messages = json.load(open('history.json', 'r', encoding='utf-8'))
    # 3.2 然后将字典转换成消息
    chat_messages = messages_from_dict(messages)
    print(f'chat_messages-->{chat_messages}')

def demo02():
    """
    使用LangGragh中的InMemorySaver，模拟不同的线程记忆是隔离的。
    :return:
    """
    from langgraph.checkpoint.memory import InMemorySaver
    from langchain.agents import create_agent
    from langchain.messages import HumanMessage
    from langchain_ollama import OllamaLLM
    import time

    # from langchain_openai import ChatOpenAI
    # temperature 如果是提取内容、分类、摘要，temperature=0.5以下，创作、文案、广告词、找灵感，temperature=0.5以上
    # openai_api_key 如果环境变量中设置了key，就使用环境变量中的key，否则使用代码中的key："sk-xxxx"，需要改成自己的。
    # model = ChatOpenAI(model_name="qwen-plus",
    #                    base_url =os.environ.get('base_url','https://dashscope.aliyuncs.com/compatible-mode/v1'),
    #                    openai_api_key = os.environ.get('ANTHROPIC_AUTH_TOKEN',"sk-xxxx"),
    #                    temperature=0.9)

    # 1 创建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2 创建一个InMemorySaver对象，用来保存对话信息
    saver = InMemorySaver()
    # 3 创建一个带有时间的线程的配置。
    config = {"configurable":{"thread_id":str(int(time.time()))}}
    # 4 创建一个代理
    agent = create_agent(
        model = model,
        tools=[],
        checkpointer=saver,
        system_prompt="按用户的要求输出"
    )
    # 5 第一轮的对话输入
    input_1 = {"messages":[HumanMessage(content="你好，我叫小呆")]}
    # 6 使用代理进行对话
    response_a = agent.invoke(input = input_1, config = config)
    print(response_a)
    # 7 第二对话（是否记得之前的信息）
    input_2 = {"messages":[HumanMessage(content="我叫啥？")]}
    response_b = agent.invoke(input = input_2, config = config)
    print(response_b)

    # 8 新建一个线程， 模拟新的会话
    config1 = {"configurable": {"thread_id": str(int(time.time()))}}
    response_c = agent.invoke(input = input_2, config = config1)
    print(response_c)




def demo03():
    """
    课件中的代码
    :return:
    """
    from langchain.agents import create_agent
    from langgraph.checkpoint.memory import InMemorySaver
    from langchain.messages import HumanMessage
    from langchain_ollama import OllamaLLM
    import time

    # 初始化大模型，这里使用的是 Qwen 的聊天模型
    model = OllamaLLM(model="qwen2.5:7b")

    # 创建内存保存器 (Checkpointer)
    # 这是 LangGraph 的核心概念之一，用于在对话过程中保存和恢复状态（记忆）
    checkpointer = InMemorySaver()

    # 定义 Agent 的配置
    # "thread_id" (线程ID) 非常关键：它相当于对话的 ID，用于区分不同的会话记忆
    # 使用时间戳作为 ID，确保每次运行脚本时的线程 ID 不同（但在同一次运行中复用）
    timestamp = time.time()
    config = {
        "configurable": {"thread_id": f"{int(timestamp)}"}
    }

    # 创建 Agent 实例
    # model: 指定使用的底层大模型
    # tools: 工具列表，这里为空，表示 Agent 只能进行对话，不能调用外部工具（如搜索、计算器等）
    # checkpointer: 传入上面的内存保存器，赋予 Agent 记忆能力
    # system_prompt: 设定 Agent 的角色和行为模式
    agent = create_agent(
        model=model,
        tools=[],
        checkpointer=checkpointer,
        system_prompt="你是一个翻译官，擅长中英互译。"
    )

    # 第一轮对话输入
    input_1 = {
        "messages": [HumanMessage("你好，我叫小呆。")]
    }

    # 调用 Agent (Response A)
    # 使用 config，这意味着这次对话会记录在 thread_id 对应的内存中
    # Agent 会记住 "我叫小呆" 这个信息
    response_a = agent.invoke(
        input=input_1,
        config=config
    )

    # 第二轮对话输入（测试是否记得之前的信息）
    input_2 = {
        "messages": [HumanMessage("你好，我叫什么？")]
    }

    # 定义一个新的配置 (config_2)，使用完全不同的 thread_id
    # 这代表开启了一个全新的、独立的对话会话
    config_2 = {
        "configurable": {"thread_id": f"{int(time.time())}"}  # 这里生成了一个新的时间戳 ID
    }

    # 调用 Agent (Response B)
    # 使用新的 config_2，Agent 看不到 config_1 中的历史记录
    # 因此，Agent 应该不知道用户叫 "小呆"，因为它处于一个新的 "线程" 中
    response_b = agent.invoke(
        input=input_2,
        config=config_2
    )

    # 调用 Agent (Response C)
    # 再次使用最初的 config
    # 这会恢复到第一个会话的记忆中
    # Agent 应该能回想起用户叫 "小呆"，因为它共享同一个 thread_id
    response_c = agent.invoke(
        input=input_2,
        config=config
    )

    # 输出结果进行对比
    print("Response A (第一次对话):")
    print(response_a)

    print("\nResponse B (新线程，无记忆):")
    print(response_b)

    print("\nResponse C (回到原线程，有记忆):")
    print(response_c)
if __name__ == '__main__':
    # demo01()
    demo02()