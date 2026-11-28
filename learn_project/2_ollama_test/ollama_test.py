#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: ollama_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/14
描述: 
"""

def demo01():
    """
    直接对话方式
    :return:
    """
    import ollama
    # 聊天式
    # 在命令行中通过 ollama list 的方式查看有哪些模型可以使用。
    response = ollama.chat(model='qwen2.5:1.5b',
                           messages=[{'role': 'user', 'content': '为什么天空是蓝色的？', }])
    print(response)
    print(response['message']['content'])
    # 生成式
    ## response = ollama.generate(model='qwen2:1.5b', prompt='为什么天空是蓝色的？')

def demo02():
    """
    使用url方式
    :return:
    """

    from ollama import Client
    client = Client(host = 'http://127.0.0.1:11434')
    response = client.chat(model='qwen2.5:1.5b',
                           messages=[{'role': 'user', 'content': '为什么天空是蓝色的？', }])
    print(response['message']['content'])

def demo03():
    """
    使用流式方式调用ollama模型
    :return:
    """
    import ollama
    # 聊天式
    # 在命令行中通过 ollama list 的方式查看有哪些模型可以使用。
    response = ollama.chat(model='qwen2.5:1.5b',
                           messages=[{'role': 'user', 'content': '为什么天空是蓝色的？', }],
                           stream=True)
    for chunk in response:
        print(chunk['message']['content'], end='')


def demo04():
    """
    使用langchain调用ollama模型
    :return:
    """
    from langchain_community.llms import Ollama
    host = '127.0.0.1'
    port = 11434
    llm = Ollama(base_url=f"http://{host}:{port}", model="qwen2.5:1.5b", temperature=0)
    response = llm.invoke("你是谁")
    print(response)


def demo05():
    """
    使用request方式连接ollama
    :return:
    """
    import requests
    url = "http://127.0.0.1:11434/api/chat"
    payload = {
        "model": "qwen2.5:1.5b",
        "messages": [
            {
                "role": "user",
                "content": "为什么天空是蓝色的？",
            }
        ],
        "stream": True,
    }
    response = requests.post(url, json=payload)
    for chunk in response.iter_lines():
        print(chunk.decode('utf-8'))


# print(__name__)
if __name__ == '__main__':
    # demo01()
    # demo02()
    # demo03()
    # demo04()
    demo05()