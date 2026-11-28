#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: jeiba_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/21
描述: 
"""
import jieba

def preprocess_text(text):
    """
    使用jieba分词，将输入的文本分词后返回列表
    :param text:
    :return:
    """
    # 将text转成小写然后在切分
    words = jieba.lcut(text.lower())
    print("lcut结果：", words)
    print("lcut类型：", type(words))

    # 全模式, 词会分的比较细
    words = jieba.lcut(text.lower(), cut_all=True)
    print("lcut结果cut_all=True：", words)
    print("lcut类型cut_all=True：", type(words))

    # generator模式
    words = jieba.cut(text.lower())
    print("cut类型：", type(words))
    for i, w in enumerate(words):
        print(i, w)

    # 搜索引擎模式, 词会分的比较细
    words = jieba.cut_for_search(text.lower())
    print("cut_for_search结果：", words)
    print("cut_for_search类型：", type(words))
    for i, w in enumerate(words):
        print(i, w)

    return words

words = preprocess_text("我是一个精通dify，大模型工程师月薪10W")
print(words)