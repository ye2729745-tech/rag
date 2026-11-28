#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 6_indexs_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/15
描述: 
"""
from nltk.corpus.reader import documents


def demo01():
    """
    使用langchain 文档读取包，读取文件，打印内容
    :return:
    """
    # 因为最初的包没有考虑此依赖，所以使用第二种方式。
    # from langchain_unstructured import UnstructuredLoader
    # loader = UnstructuredLoader("衣服属性.txt",encoding = 'utf8')
    # data = loader.load()
    # print(data)
    # print(len(data))
    # print(data[0])

    from langchain_community.document_loaders import TextLoader
    loader = TextLoader("衣服属性.txt",encoding = 'utf8')
    data = loader.load()
    print(data)
    print(len(data))
    print(data[0])

def demo02():
    """
    使用Langchain的文本分割器对文本进行分割。
    :return:
    """
    from langchain_text_splitters import CharacterTextSplitter
    from langchain_core.documents import Document

    # 1. 实例化文本分割器
    text_splitter = CharacterTextSplitter(separator=" ", chunk_size=5, chunk_overlap=1)

    # 2. 切分一句话
    result = text_splitter.split_text("a  b c d e f")
    print(result)
    # ['a b c', 'c d e', 'e f']

    # 3. 切多句话
    result = text_splitter.create_documents(["a b c d e f", "e f g h"])
    # print(result)
    # [Document(metadata={}, page_content='a b c'), Document(metadata={}, page_content='c d e'), Document(metadata={}, page_content='e f'),
    # Document(metadata={}, page_content='e f g'), Document(metadata={}, page_content='g h')]

    # 4. 切分文档对象
    # 切分完成的子块带有文档的元数据。
    result = text_splitter.split_documents([Document(page_content="a b c d e f", metadata={"id": "1"})])
    # print(result)
    # [
    #   Document(metadata={'id': '1'}, page_content='a b c'),
    #   Document(metadata={'id': '1'}, page_content='c d e'),
    #   Document(metadata={'id': '1'}, page_content='e f')
    #  ]

def demo03():
    """
    使用Langchain中的递归切分，给一个示例文本，切分
    :return:
    """
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    # 1. 实例化文本分割器
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=50,  # 每个块做多chunk_size个字符，从上到下切分，尽量满足chunk_size。合并并不准确，满足就停止比较好理解。
        chunk_overlap=6,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
        # ""空的字符放到最后。如果已经写了逗号、句号，尽量不要写""
        # 如果是英文，可以不要空格" "，尝试加 英文标点，比如, . ！ ？
        # separators=["\n\n", "\n", " ","。", ""],
        # 可以加其他分隔符，句号。感叹号。问号。逗号。
        # separators=["\n\n", "\n", " "],
    )

    # 2 示例文本
    text = """
    人工智能正在快速发展，尤其是大语言模型的应用，正在改变人类的工作方式。
    它们可以帮助人们进行写作、代码生成、甚至是科研探索。
    相比之下，新能源的发展同样重要。
    电动车和太阳能正在逐渐替代传统能源，减少碳排放，对全球环境保护至关重要。
    """

    # 3 切分
    result = text_splitter.split_text(text)
    print(result)
    print(len(result))

def demo04():
    """
    使用langchain中的语义分割器，分割示例文档。
    :return:
    """
    from langchain_experimental.text_splitter import SemanticChunker
    from langchain_ollama import OllamaEmbeddings

    # 1. 创建嵌入模型
    model = OllamaEmbeddings(model="mxbai-embed-large")

    # 2. 创建语义分割器
    chunker = SemanticChunker(
        embeddings = model,
        # 窗口，对比窗口之间的向量，默认为1，一般设置成3
        # 窗口大小为 当前句子 前1句和后1句。
        buffer_size= 1,
        # 是否添加开始索引，文本在整体文档中的起始位置。
        add_start_index = True,
        # 切分的百分位数，越高切分的块越少，越低切分的越多
        breakpoint_threshold_type = "percentile",
        breakpoint_threshold_amount = 50,
        # 自动选出**语义距离最大的前 N 个分割点**，强制最终切成 N 块。
        # 适用场景：你明确控制文档最终输出多少段。
        # 冲突提醒：设置 number_of_chunks 后，threshold 相关参数失效。
        # number_of_chunks = None,
        # 按给定的标点切分成小的句子。
        # 如果不设置，中文是无法切分。
        sentence_split_regex = r"(?<=[。？！])\s+",
        # 切分完成后，**任何小于该长度的小块会被合并到相邻 chunk**。
        # 生效时机是**所有分割点确定、组装好 Chunk 之后，才执行合并规则**。
        # 也就是先切分，在合并，
        # 而现在代码中的 min_chunk_size=10没有把最后空字串合并，是因为空字串自成一个chunk，后边没有可以合并的文字了。
        # 可以通过手动过滤删除。
        min_chunk_size = 10
    )

    # 3. 分割
    text = """
    人工智能正在快速发展，尤其是大语言模型的应用，正在改变人类的工作方式。
    它们可以帮助人们进行写作、代码生成,甚至是科研探索。
    
    相比之下，新能源的发展同样重要。
    电动车和太阳能正在逐渐替代传统能源，减少碳排放，对全球环境保护至关重要。
    """
    # 文本切分
    # result = chunker.split_text(text)
    # print(result)
    # # 4. 打印看下结果
    # for i,d in enumerate(result):
    #     print(i,d)
    #     print("*" * 80)


    # 文档切分，带上索引，可以在页面做定位。
    from langchain_core.documents import Document
    result = chunker.split_documents([Document(text)])
    print(result)
    # [Document(metadata={'start_index': 0}, page_content='\n    人工智能正在快速发展，尤其是大语言模型的应用，正在改变人类的工作方式。 它们可以帮助人们进行写作、代码生成,甚至是科研探索。'),
    # Document(metadata={'start_index': 67}, page_content='相比之下，新能源的发展同样重要。 电动车和太阳能正在逐渐替代传统能源，减少碳排放，对全球环境保护至关重要。'),
    # Document(metadata={'start_index': 120}, page_content='')]


def demo05():
    """
    使用langchain中的md文档切分器，切割示例文档。
    :return:
    """
    from langchain_text_splitters import MarkdownHeaderTextSplitter
    # 1. 创建一个映射表，将标题的分隔符和标题级别对应起来
    headers_to_split_on = [
        ("#", "header 1"),
        ("##", "header 2"),
        ("###", "header 3"),
        ("####", "header 4"),
    ]

    # 2. 构建切分器
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers = False
    )

    # 3. 切分一个示例
    md_text = "# Header 1\nSome text\n## Header 2\nMore text\n### Header 3\nEven more text"
    result = splitter.split_text(md_text)
    print(result)
    # [Document(metadata={'header 1': 'Header 1'}, page_content='Some text'),
    # Document(metadata={'header 1': 'Header 1', 'header 2': 'Header 2'}, page_content='More text'),
    # Document(metadata={'header 1': 'Header 1', 'header 2': 'Header 2', 'header 3': 'Header 3'}, page_content='Even more text')]

    # [Document(metadata={'header 1': 'Header 1'}, page_content='# Header 1\nSome text'),
    # Document(metadata={'header 1': 'Header 1', 'header 2': 'Header 2'}, page_content='## Header 2\nMore text'),
    # Document(metadata={'header 1': 'Header 1', 'header 2': 'Header 2', 'header 3': 'Header 3'}, page_content='### Header 3\nEven more text')]


def demo06():
    """
    使用langchain框架，加载pku数据，字符切分，使用向量模型将切分列表向量化，存储到chromadb中
    给一个query，从chromadb查询相似的文本。
    :return:
    """
    from langchain_community.document_loaders import TextLoader
    from langchain_text_splitters import CharacterTextSplitter
    from langchain_ollama import OllamaEmbeddings
    from langchain_chroma import Chroma

    # 1. 加载文档
    loader = TextLoader("pku.txt", encoding="utf-8")
    docs = loader.load()
    print("docs: ",docs)

    # 2. 切分文档
    text_spliter = CharacterTextSplitter(chunk_size=50, separator="\n\n", chunk_overlap=10)
    docs_list = text_spliter.split_documents(docs)
    print(len(docs_list))

    # 3. 向量化, 存储到chromadb中
    model = OllamaEmbeddings(model="mxbai-embed-large")
    chromadb = Chroma.from_documents(
        documents = docs_list,
        embedding = model,
        persist_directory = "chroma_db"
    )

    # 4. 给示例查询
    query = "1937年北京大学发生了什么？"
    result = chromadb.similarity_search(query,k=2)
    print(result)


def demo07():
    """
    使用langchain使用as_retriever方法从chromadb中检索相似文本。
    :return:
    """
    from langchain_chroma import Chroma
    from langchain_ollama import OllamaEmbeddings

    # 1. 创建向量模型
    model = OllamaEmbeddings(model="mxbai-embed-large")
    # 2. 加载向量库
    chromadb = Chroma(persist_directory="chroma_db", embedding_function=model)
    # 3. 创建向量库的检索器
    query = "937年北京大学发生了什么？"
    retriever = chromadb.as_retriever(search_kwargs = {"k":2})
    result = retriever.invoke(query)
    print(result)
    # print(result)
    # [Document(id='60a67144-9bbd-4ef7-9be7-bf8e80edcb6f', metadata={'source': 'pku.txt'}, page_content='北京大学创办于1898年，是戊戌变法的产物，也是中华民族救亡图存、兴学图强的结果，初名京师大学堂，是中国近现代第一所国立综合性大学，辛亥革命后，于1912年改为现名。'),
    # Document(id='d5d85f14-5ff6-4736-8658-73bc3f999b4f', metadata={'source': 'pku.txt'}, page_content='1937年卢沟桥事变后，北京大学与清华大学、南开大学南迁长沙，共同组成国立长沙临时大学。1938年，临时大学又西迁昆明，更名为国立西南联合大学。抗日战争胜利后，北京大学于1946年10月在北平复员。')]

if __name__ == '__main__':
    # demo01()
    # demo02()
    # demo03()
    # demo04()
    # demo05()
    demo06()
    demo07()