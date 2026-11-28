#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 4_parser_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/15
描述: 
"""
import os



def demo01():
    """
    使用Langchain中字符串解析器，将模型的输出转换成字符串类型，和没有转换的输出做对比。
    :return:
    """
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM

    # 1 创建模型
    model1 = OllamaLLM(model="qwen2.5:7b")
    from langchain_openai import ChatOpenAI
    # temperature 如果是提取内容、分类、摘要，temperature=0.5以下，创作、文案、广告词、找灵感，temperature=0.5以上
    # openai_api_key 如果环境变量中设置了key，就使用环境变量中的key，否则使用代码中的key："sk-xxxx"，需要改成自己的。
    model = ChatOpenAI(model_name="qwen-plus",
                       base_url =os.environ.get('base_url','https://dashscope.aliyuncs.com/compatible-mode/v1'),
                       openai_api_key = os.environ.get('ANTHROPIC_AUTH_TOKEN',"sk-xxxx"),
                       temperature=0.9)
    # 2 构建提示词
    prompt = ChatPromptTemplate.from_template("解释{topic}是什么？回答控制20字以内")
    # 3 创建一个链
    chain1 = prompt | model
    # 4 输入参数给模型，获取模型输出
    response = chain1.invoke({"topic": "机器学习"})
    print(response)
    print(type(response))

    # <class 'langchain_core.messages.ai.AIMessage'>
    print("*" * 80)

    # 5 带有字符串解析器的链
    parser = StrOutputParser()
    chain2 = prompt | model | parser

    # 6 输入参数给模型，获取模型输出
    response = chain2.invoke({"topic": "机器学习"})
    print(response)
    print(type(response))
    # <class 'str'> 的子类 ，可以从 langchain_core.messages.base 找到 TextAccessor，继承了strclass TextAccessor(str)
    # <class 'langchain_core.messages.base.TextAccessor'>

def demo02():
    """
    使用Langchain中的列表解析器，将模型的输出转化成列表
    :return:
    """
    from langchain_core.output_parsers import CommaSeparatedListOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM

    # 1. 实例化模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2 创建列表的解析器
    parser = CommaSeparatedListOutputParser()
    # 3 拿出列表解析器的提示词
    format_instructions = parser.get_format_instructions()
    print("format_instructions: ", format_instructions)
    # Your response should be a list of comma separated values, eg: `foo, bar, baz` or `foo,bar,baz`
    # 4 构建提示词模板
    prompt = ChatPromptTemplate.from_template("用中文列出{topic}的五个最重要特点。\n{format_instructions}")
    # 5 构建一个链
    chain = prompt | model | parser
    # 6 输入参数给模型，获取模型输出
    response = chain.invoke({
        "format_instructions": format_instructions,
        "topic": "机器学习"
    })
    print(response)
    print(type(response))
    # ['监督学习', '无监督学习', '特征工程', '模型选择', '泛化能力']
    # <class 'list'>

def demo03():
    """
    使用Langchain中的json解析器，将模型的输出转化成json
    :return:
    """
    from langchain_core.output_parsers import JsonOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM

    # 实例化模型
    model = OllamaLLM(model="qwen2.5:7b")

    # 创建JSON解析器
    json_parser = JsonOutputParser()

    # 创建带格式说明的提示模板
    json_format_instructions = json_parser.get_format_instructions()
    # Return a JSON object.
    json_prompt = ChatPromptTemplate.from_template(
        "生成一个包含{person}基本信息的JSON。应包括姓名、职业、年龄和技能列表, 不要包含任何注释或额外说明。\n{format_instructions}"
    )
    # 组合组件
    json_chain = json_prompt | model | json_parser
    # 调用链
    result = json_chain.invoke({
        "person": "雷军",
        "format_instructions": json_format_instructions
    })

    print(result)
    print(type(result))
    # {'name': '雷军', 'occupation': '企业家', 'age': 58, 'skills': ['企业管理', '市场营销', '科技创新']}
    # <class 'dict'>

def demo04():
    """
    使用Langchain的pydantic解析器，将数据模型传入解析器，再构建提示词模板，传入模型，输入参数生成。
    """
    from langchain_core.output_parsers import PydanticOutputParser
    from pydantic import BaseModel,Field
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM
    from typing import List

    # 1. 创建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2. 创建数据模型
    # 定义Pydantic模型
    class Movie(BaseModel):
        title: str = Field(description="电影标题")
        director: str = Field(description="导演姓名")
        year: int = Field(description="上映年份")
        genre: List[str] = Field(description="电影类型")
        rating: float = Field(description="评分（1-10）")

    # 3. 构建pydantic的解析器
    parser = PydanticOutputParser(pydantic_object=Movie)

    # 4. 构建提示词模板
    prompt = ChatPromptTemplate.from_template("生成一部{genre}电影的信息，需要真实的电影，不要自己编。\n{format_instructions}")

    # 5. 创建链
    chain = prompt | model | parser

    # 6. 输入参数给模型，获取模型输出
    format_instructions = parser.get_format_instructions()
    print("format_instructions: ", format_instructions)
    response = chain.invoke({
        "format_instructions": format_instructions,
        "genre": "动作"
    })
    print(response)
    print(type(response))
    # title='速度与激情9' director='罗森·摩尔' year=2021 genre=['动作', '犯罪'] rating=7.3
    # <class '__main__.demo04.<locals>.Movie'>

def demo05():
    """
    使用Langchain构建自定义的解析器，继承 BaseOutputParser，重写parse和get_format_instructions.
    实例化自定义解析器，
    构建模型，
    提示词模板，
    构建一个链
    传参给链并生成
    :return:
    """
    from langchain_core.output_parsers import BaseOutputParser
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_ollama import OllamaLLM
    from typing import Dict, Any

    # 1. 构建模型
    model = OllamaLLM(model="qwen2.5:7b")
    # 2. 创建自定义的解析器
    class CustomKeyValueParser(BaseOutputParser[Dict[str, Any]]):
        """解析形如'key: value'的文本"""

        def parse(self, text: str) -> Dict[str, Any]:
            """从文本中解析键值对"""
            result = {}
            lines = text.strip().split('\n')

            for line in lines:
                if ':' in line:
                    key, value = line.split(':', 1)
                    result[key.strip()] = value.strip()

            return result

        def get_format_instructions(self) -> str:
            """提供格式指导给模型"""
            return """请以'键: 值'的格式返回信息，每行一个键值对。
                    例如：
                    名称: 爱因斯坦
                    职业: 物理学家
                    贡献: 相对论"""

    # 3. 实例化自定义的解析器
    parser = CustomKeyValueParser()

    # 4. 构建提示词模板
    prompt = ChatPromptTemplate.from_template("提供关于{person}的基本信息。\n{format_instructions}")

    # 5. 创建链
    chain = prompt | model | parser

    # 6. 输入参数给模型，获取模型输出
    response = chain.invoke({
        "person": "雷军",
        "format_instructions": parser.get_format_instructions()
    })
    print(response)
    print(type(response))
    # {'名称': '雷军', '职业': '企业家、投资家', '贡献': '创立小米公司', '出生日期': '1973年7月15日', '毕业院校': '北京大学信息管理系'}
    # <class 'dict'>



if __name__ == '__main__':
    # demo01()
    # demo02()
    # demo03()
    # demo04()
    demo05()