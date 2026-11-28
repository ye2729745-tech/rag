#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 2_prompts_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/15
描述: 
"""
import os

from onnxruntime.transformers.models.stable_diffusion.benchmark import example_prompts


def demo01():
    """
    使用Langchain的提示词模板构建提示词，然后将参数传入，给到大模型输出。
    :return:
    """
    from langchain_core.prompts import PromptTemplate
    from langchain_ollama import OllamaLLM
    import os
    # 1. 创建模型
    model1 = OllamaLLM(model="qwen2.5:7b")

    from langchain_openai import ChatOpenAI
    # temperature 如果是提取内容、分类、摘要，temperature=0.5以下，创作、文案、广告词、找灵感，temperature=0.5以上
    # openai_api_key 如果环境变量中设置了key，就使用环境变量中的key，否则使用代码中的key："sk-xxxx"，需要改成自己的。
    model = ChatOpenAI(model_name="qwen-plus",
                       base_url=os.environ.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key=os.environ.get('ANTHROPIC_AUTH_TOKEN', "sk-xxxx"),
                       temperature=0.9)

    # 2. 创建提示词模板
    prompt = PromptTemplate(
        input_variables = ["lastname"],
        template ="我的邻居姓{lastname}，他生了个儿子，给他儿子起个名字")

    # 3. 将参数传入，形成完整的提示词
    prompt_text = prompt.format(lastname="王")

    # 4. 将完整提示词给到模型做输出
    response = model.invoke(prompt_text)
    print(response)
    print(response.content)

def demo02():
    """
    使用Langchain中的few shot 提示词模板构建提示词，输入给模型做生成。
    :return:
    """
    from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
    from langchain_openai import ChatOpenAI
    # temperature 如果是提取内容、分类、摘要，temperature=0.5以下，创作、文案、广告词、找灵感，temperature=0.5以上
    # openai_api_key 如果环境变量中设置了key，就使用环境变量中的key，否则使用代码中的key："sk-xxxx"，需要改成自己的。
    model1 = ChatOpenAI(model_name="qwen-plus",
                       base_url=os.environ.get('base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key=os.environ.get('ANTHROPIC_AUTH_TOKEN', "sk-xxxx"),
                       temperature=0.9)

    from langchain_ollama import OllamaLLM
    # 1. 创建模型
    model = OllamaLLM(model="qwen2.5:7b")
    example = [
        {"word": "开心", "antonym": "难过"},
        {"word": "高", "antonym": "矮"}]
    prompt = """
        单词: {word}
        反义词: {antonym}\\n
        """
    example_prompts = PromptTemplate(input_variables=["word", "antonym"], template=prompt)
    # 2. 创建 few shot 提示词
    # 入参：examples 传入的少量样本
    # example_prompt：样本的提示词，所有的样本需要按照这个样本构建
    # prefix 放到样本之前的提示词
    # suffix 放到样本之后的提示词
    # input_variables 样本的输入变量
    # example_separator 样本之间的分隔符
    few_shot_prompt = FewShotPromptTemplate(
        examples = example,
        example_prompt=example_prompts,
        prefix="请给出单词的相反词",
        suffix="单词: {input}\\n反义词:",
        input_variables=["input"],
        example_separator="\\n",
    )
    # 3. 将参数传入，形成完整的提示词
    few_shot_prompt_text = few_shot_prompt.format(input="粗")
    print("最终的提示词：",few_shot_prompt_text)
    # 4. 将完整提示词给到模型做输出
    response = model.invoke(few_shot_prompt_text)
    print(response)
    # 反义词: 细
    # print(response.content)

def demo03():
    """
    需要构建一个对话提示词模板，传入给模型做生成
    :return:
    """
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM
    # 1 构建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2 定义提示词模板
    template_str = "请将{input}翻译成中文"
    prompt = ChatPromptTemplate.from_template(template_str)
    # 3 传入参数，将提示词构建完整
    prompt_text = prompt.format_messages(input="hello")
    # 4 模型做输出
    response = model.invoke(prompt_text)
    print(response)
    # hello 翻译成中文是“你好”。

def demo04():
    """
    使用Langchain的带有角色的提示词模板构建系统提示词、用户提示，传入参数，给到模型生成。
    :return:
    """
    from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate
    from langchain_core.messages import SystemMessage
    from langchain_ollama import OllamaLLM
    # 1. 创建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2. 构建系统提示词
    system_template = SystemMessage("你是取名专家。")
    print("类型：",type(system_template))
    # 3. 构建用户提示词
    human_template = HumanMessagePromptTemplate.from_template("我的邻居姓{lastname}，他生了个儿子，给他儿子起个名字。")
    print("类型：", type(human_template))
    # 4. 构建提示词模板
    prompt = ChatPromptTemplate.from_messages([system_template,human_template])
    # 5. 将参数传入，形成完整的提示词
    prompt_text = prompt.format_messages(lastname="王")
    # 6. 将完整提示词给到模型做输出
    response = model.invoke(prompt_text)
    print(response)
    
def demo05():
    """
    使用Langchain构建对话提示词模板，中间需要传入历史消息，使用place holder占位。
    将系统提示、历史消息、用户问题传入模型，生成。
    :return:
    """
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import SystemMessage, HumanMessage
    from langchain_ollama import OllamaLLM
    # 1 创建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2 构建对话提示词模板
    prompt = ChatPromptTemplate(
        [("system","给出每个单词的反义词"),
         MessagesPlaceholder("history"),
         ("human","{input}"),
         ]
    )
    history = [
        HumanMessage(content="开心"),
        SystemMessage(content="难过"),
        HumanMessage(content="高"),
        SystemMessage(content="矮"),
    ]
    # history = [
    #     ("human","开心"), ("ai","难过"),
    #     ("human","高"), ("ai","矮"),
    # ]
    # 3. 构建完整提示词，历史消息可以认为是few shot示例
    prompt_text = prompt.format_messages(history=history,input="粗")
    # 4 将完整提示词给到模型做输出
    response = model.invoke(prompt_text)
    print(response)

if __name__ == '__main__':
    # 通用提示词模板构建。zero shot prompt，few shot prompt
    # demo01()
    # demo02()
    # 对话提示词模板的构建
    # demo03()
    # 带有角色的提示词模板构建
    # demo04()
    demo05()