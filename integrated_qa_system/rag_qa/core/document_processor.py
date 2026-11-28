#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: document_processor.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/23
描述: 
"""
import os.path

# 导入不同文件类型的加载器
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders.markdown import UnstructuredMarkdownLoader
from integrated_qa_system.rag_qa.edu_document_loaders import OCRIMGLoader,OCRPDFLoader,OCRPPTLoader,OCRDOCLoader
# 导入所有的切分方法
from langchain_text_splitters import MarkdownTextSplitter
from integrated_qa_system.rag_qa.edu_text_spliter import AliTextSplitter,ChineseRecursiveTextSplitter
# 其他配置等
from datetime import datetime
from integrated_qa_system.base.config import config
from integrated_qa_system.base.logger import logger

# 定义支持的文件类型及其对应的加载器字典
document_loaders = {
    # 文本文件使用 TextLoader
    ".txt": TextLoader,
    # PDF 文件使用 OCRPDFLoader
    ".pdf": OCRPDFLoader,
    # Word 文件使用 OCRDOCLoader
    ".docx": OCRDOCLoader,
    # PPT 文件使用 OCRPPTLoader
    ".ppt": OCRPPTLoader,
    # PPTX 文件使用 OCRPPTLoader
    ".pptx": OCRPPTLoader,
    # JPG 文件使用 OCRIMGLoader
    ".jpg": OCRIMGLoader,
    # PNG 文件使用 OCRIMGLoader
    ".png": OCRIMGLoader,
    # Markdown 文件使用 UnstructuredMarkdownLoader
    ".md": UnstructuredMarkdownLoader
}

def load_document_from_directory(directory_path):
    """
    从给定的文件夹下，加载所有的文件，并且添加上元数据，放到列表中返回
    :param directory_path:
    :return:
    """
    # 最终要返回的列表
    documents = []
    # 所有支持的文件类型。为了后边能够判断是否可以解析。
    supported_extensions = document_loaders.keys()
    # 取文档的学科，后边需要放到元数据中。
    source = os.path.basename(directory_path).replace("_data","")

    # 遍历文件夹下的所有文件
    for root,dirs,files in os.walk(directory_path):
        # 会遍历所有文件夹，拿到当前的路径、文件夹名、文件名
        # D:\北京33期共享\3_代码\integrated_qa_system\rag_qa\data ['ai_data', 'java_data'] []
        # D:\北京33期共享\3_代码\integrated_qa_system\rag_qa\data\ai_data [] ['LLM基础知识.pdf', '人工智能就业课课程大纲.docx']
        # D:\北京33期共享\3_代码\integrated_qa_system\rag_qa\data\java_data [] []
        # print(root,dirs,files)
        for file in files:

            # 拿到所有文件的绝对路径
            file_path = os.path.join(root,file)
            # 获取文件的后缀名，判断是否支持，以及不同的解析方式可能传参不一样。
            file_extension = os.path.splitext(file)[-1].lower()
            if file_extension in supported_extensions:
                # 获取加载器，举例比如传入的是".txt"，返回的是TextLoader, 也就是loader_class=TextLoader
                loader_class = document_loaders[file_extension]
                # 区分txt的加载和其他的加载不同
                if file_extension == ".txt":
                    loader = loader_class(file_path,encoding = 'utf-8')
                else:
                    loader = loader_class(file_path)

                # 直接加载
                load_docs = loader.load()
                # 增加元数据
                for doc in load_docs:
                    doc.metadata["source"] = source
                    doc.metadata["file_path"] = file_path
                    doc.metadata["timestamp"] = datetime.now().isoformat()
                    # 将所有文档放到列表中
                    documents.append(doc)

    return documents

def process_documents(directory_path,
                      parent_chunk_size=config.PARENT_CHUNK_SIZE,
                      chunk_overlap = config.CHUNK_OVERLAP,
                      child_chunk_size = config.CHILD_CHUNK_SIZE):
    """
    对加载好的文档，进行父子块切分，子块加入父块相关的元数据，返回子块document对象列表。
    :param documents:
    :return:
    """
    # 读取所有文档
    # [
    #   document(metadata(),page_content()),
    #   document(metadata(),page_content())
    # ]
    documents = load_document_from_directory(directory_path)

    # 初始化切分方式，中文递归和md
    parent_splitter = ChineseRecursiveTextSplitter(chunk_size=parent_chunk_size, chunk_overlap=chunk_overlap)
    child_splitter = ChineseRecursiveTextSplitter(chunk_size=child_chunk_size, chunk_overlap=chunk_overlap)
    markdown_parent_splitter = MarkdownTextSplitter(chunk_size=parent_chunk_size, chunk_overlap=chunk_overlap)
    markdown_child_splitter = MarkdownTextSplitter(chunk_size=child_chunk_size, chunk_overlap=chunk_overlap)

    # 循环处理 documents 文档
    child_chunks = []
    for i,doc in enumerate(documents):
        # 根据文档的类型选择不同的切分方式
        file_extension = os.path.splitext(doc.metadata.get("file_path",""))[1].lower()
        is_markdown = (file_extension == ".md")
        parent_splitter = markdown_parent_splitter if is_markdown else parent_splitter
        child_splitter = markdown_child_splitter if is_markdown else child_splitter

        # 切分父块
        parent_docs = parent_splitter.split_documents([doc])
        # 循环父块，生成父块id
        for j,parent_doc in enumerate(parent_docs):
            # 第几个doc，第几个父块
            parent_id = f"doc_{i}_parent_{j}"

            # 切分子块
            sub_chunks = child_splitter.split_documents([parent_doc])
            # 循环子块，加入元数据
            for k, sub_chunk in enumerate(sub_chunks):
                sub_chunk.metadata["parent_id"] = parent_id
                sub_chunk.metadata["id"] = f"{parent_id}_child_{k}"
                sub_chunk.metadata["parent_content"] = parent_doc.page_content
                # 将所有子块放到列表中
                child_chunks.append(sub_chunk)

    # 返回所有子块
    return child_chunks


if __name__ == '__main__':
    # todo 传入 ai_data 带有学科名称的文件夹，否则source不是真实的学科。
    # documents = load_document_from_directory(r"D:\北京33期共享\3_代码\integrated_qa_system\rag_qa\data\ai_data")
    # print(documents)
    child_chunks = process_documents(r"D:\pycharm\rag2\integrated_qa_system\rag_qa\data\ai_data")
    print(len(child_chunks))
    print(child_chunks[0])
