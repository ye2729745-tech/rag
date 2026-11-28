#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件名: 1_milvus_test.py
作者: ZZS
项目: 3_代码
创建日期: 2026/8/18
描述: 
"""

from pymilvus import MilvusClient, DataType, AnnSearchRequest, RRFRanker,WeightedRanker
import random


def demo01():
    """
    构建milvus客户端，并创建一个库 milvus_demo.db
    :return:
    """
    # 如果使用本地docker使用127.0.0.1,如果是虚拟机使用192.168.88.100
    client = MilvusClient(uri="http://127.0.0.1:19530")
    # client = MilvusClient(uri="192.168.88.100:19530")

    # 创建数据库
    databases = client.list_databases()
    print("目前milvus中有哪些数据库：", databases)
    # 目前milvus中有哪些数据库： ['milvus_demo1', 'default', 'cd_db_test', 'cd_test', 'itcast']
    if "milvus_demo" in databases:
        client.use_database("milvus_demo")
        print("数据库已存在")
    else:
        client.create_database("milvus_demo")
        client.use_database("milvus_demo")
        print("创建数据库成功")

    return client

def demo02(client):
    """
    创建一个集合 demo_v1，在集合中添加三个字段，id、vector、scalar1.
    把vector设置为索引，查看索引的信息。
    把scalar1设置为索引，查看下索引信息。
    :return:
    """
    # 1. 创建一个schema
    # schema = client.create_schema(auto_id=False,enable_dynamic_field=True)
    # 2. 在schema中添加需要的字段
    # schema.add_field(field_name="id",datatype=DataType.INT64,is_primary=True)
    # schema.add_field(field_name="vector",datatype=DataType.FLOAT_VECTOR,dim=5)
    # schema.add_field(field_name="scalar1",datatype=DataType.VARCHAR,max_length=100,description = "这是一个描述")
    # 3. 创建集合
    # client.create_collection(collection_name="demo_v1",schema=schema)
    # print("集合创建成功")
    # 4. 设置索引的index_params
    # index_params = client.prepare_index_params()
    # 5. 添加索引字段，IVF_FLAT、HNSW、FLAT
    # index_params.add_index(field_name="vector",index_type="",metric_type="COSINE",index_name="index_vector")
    # index_params.add_index(field_name="vector",index_type="IVF_FLAT",metric_type="COSINE",index_name="index_vector",
    #                        params={"nlist":1024,"nprobe":16})
    # M（节点的最大连接数）和 ef_construction（添加新向量时搜索邻居的节点数，建立边是候选节点）
    # index_params.add_index(field_name="vector",index_type="HNSW",metric_type="COSINE",index_name="index_vector",
    #                        params={"M":16,"efConstruction":64})
    # 6. 将index_params添加到集合中。
    # client.create_index(collection_name="demo_v1",index_params=index_params)

    # 7. 查看下索引信息
    # index = client.list_indexes(collection_name="demo_v1")
    # print("索引信息：", index)
    # index_des = client.describe_index(collection_name="demo_v1",index_name="index_vector")
    # print("index_vector索引信息：", index_des)

    # 8. 添加索引字段scalar1
    index_params = client.prepare_index_params()
    index_params.add_index(field_name="scalar1",index_type="",index_name="index_scalar1")
    client.create_index(collection_name="demo_v1",index_params=index_params)
    index = client.list_indexes(collection_name="demo_v1")
    print("索引信息：", index)


def operate_entity(client):
    """
    准备数据，然后插入到collection中
    :param client:
    :return:
    """
    # 1 准备collection
    # client.create_collection(collection_name='demo_v2', dimension=5, metric_type='IP')

    # 2 准备数据
    data = [
        {"id": 0, "vector": [0.3580376395471989, -0.6023495712049978, 0.18414012509913835, -0.26286205330961354,
                             0.9029438446296592], "color": "pink_8682"},
        {"id": 1, "vector": [0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501,
                             0.838729485096104], "color": "red_7025"},
        {"id": 2, "vector": [0.43742130801983836, -0.5597502546264526, 0.6457887650909682, 0.7894058910881185,
                             0.20785793220625592], "color": "orange_6781"},
        {"id": 3, "vector": [0.3172005263489739, 0.9719044792798428, -0.36981146090600725, -0.4860894583077995,
                             0.95791889146345], "color": "pink_9298"},
        {"id": 4, "vector": [0.4452349528804562, -0.8757026943054742, 0.8220779437047674, 0.46406290649483184,
                             0.30337481143159106], "color": "red_4794"},
        {"id": 5, "vector": [0.985825131989184, -0.8144651566660419, 0.6299267002202009, 0.1206906911183383,
                             -0.1446277761879955], "color": "yellow_4222"},
        {"id": 6, "vector": [0.8371977790571115, -0.015764369584852833, -0.31062937026679327, -0.562666951622192,
                             -0.8984947637863987], "color": "red_9392"},
        {"id": 7, "vector": [-0.33445148015177995, -0.2567135004164067, 0.8987539745369246, 0.9402995886420709,
                             0.5378064918413052], "color": "grey_8510"},
        {"id": 8, "vector": [0.39524717779832685, 0.4000257286739164, -0.5890507376891594, -0.8650502298996872,
                             -0.6140360785406336], "color": "white_9381"},
        {"id": 9, "vector": [0.5718280481994695, 0.24070317428066512, -0.3737913482606834, -0.06726932177492717,
                             -0.6980531615588608], "color": "purple_4976"}
    ]
    # 3. 插入数据
    # client.insert(collection_name='demo_v2', data=data)


    # 插入不同分区
    data = [
        {"id": 10, "vector": [-0.5570353903748935, -0.8997887893201304, -0.7123782431855732, -0.6298990746450119,
                              0.6699215060604258], "color": "red_1202"},
        {"id": 11, "vector": [0.6319019033373907, 0.6821488267878275, 0.8552303045704168, 0.36929791364943054,
                              -0.14152860714878068], "color": "blue_4150"},
        {"id": 12, "vector": [0.9483947484855766, -0.32294203351925344, 0.9759290319978025, 0.8262982148666174,
                              -0.8351194181285713], "color": "orange_4590"},
        {"id": 13, "vector": [-0.5449109892498731, 0.043511240563786524, -0.25105249484790804, -0.012030655265886425,
                              -0.0010987671273892108], "color": "pink_9619"},
        {"id": 14, "vector": [0.6603339372951424, -0.10866551787442225, -0.9435597754324891, 0.8230244263466688,
                              -0.7986720938400362], "color": "orange_4863"},
        {"id": 15, "vector": [-0.8825129181091456, -0.9204557711667729, -0.935350065513425, 0.5484069690287079,
                              0.24448151140671204], "color": "orange_7984"},
        {"id": 16, "vector": [0.6285586391568163, 0.5389064528263487, -0.3163366239905099, 0.22036279378888013,
                              0.15077052220816167], "color": "blue_9010"},
        {"id": 17, "vector": [-0.20151825016059233, -0.905239387635804, 0.6749305353372479, -0.7324272081377843,
                              -0.33007998971889263], "color": "blue_4521"},
        {"id": 18, "vector": [0.2432286610792349, 0.01785636564206139, -0.651356982731391, -0.35848148851027895,
                              -0.7387383128324057], "color": "orange_2529"},
        {"id": 19, "vector": [0.055512329053363674, 0.7100266349039421, 0.4956956543575197, 0.24541352586717702,
                              0.4209030729923515], "color": "red_9437"}
    ]

    # 创建一个分区
    # client.create_partition(collection_name='demo_v2', partition_name='partitionA')
    # 把数据插入到新分区中。
    # client.insert(collection_name='demo_v2', data=data, partition_name='partitionA')
    # print("新分区数据插入成功！")

    # 更新数据，upsert
    data = [
        {"id": 0, "vector": [-0.619954382375778, 0.4479436794798608, -0.17493894838751745, -0.4248030059917294,
                             -0.8648452746018911], "color": "black_9898"},
        {"id": 1, "vector": [0.4762662251462588, -0.6942502138717026, -0.4490002642657902, -0.628696575798281,
                             0.9660395877041965], "color": "red_7319"},
        {"id": 2, "vector": [-0.8864122635045097, 0.9260170474445351, 0.801326976181461, 0.6383943392381306,
                             0.7563037341572827], "color": "white_6465"},
        {"id": 3, "vector": [0.14594326235891586, -0.3775407299900644, -0.3765479013078812, 0.20612075380355122,
                             0.4902678929632145], "color": "orange_7580"},
        {"id": 4, "vector": [0.4548498669607359, -0.887610217681605, 0.5655081329910452, 0.19220509387904117,
                             0.016513983433433577], "color": "red_3314"},
        {"id": 5, "vector": [0.11755001847051827, -0.7295149788999611, 0.2608115847524266, -0.1719167007897875,
                             0.7417611743754855], "color": "black_9955"},
        {"id": 6, "vector": [0.9363032158314308, 0.030699901477745373, 0.8365910312319647, 0.7823840208444011,
                             0.2625222076909237], "color": "yellow_2461"},
        {"id": 7, "vector": [0.0754823906014721, -0.6390658668265143, 0.5610517334334937, -0.8986261118798251,
                             0.9372056764266794], "color": "white_5015"},
        {"id": 8, "vector": [-0.3038434006935904, 0.1279149203380523, 0.503958664270957, -0.2622661156746988,
                             0.7407627307791929], "color": "purple_6414"},
        {"id": 9, "vector": [-0.7125086947677588, -0.8050968321012257, -0.32608864121785786, 0.3255654958645424,
                             0.26227968923834233], "color": "brown_7231"}
    ]

    # res = client.upsert(collection_name='demo_v2', data=data)
    # print(res)
    # {'upsert_count': 10}

    # 更新分区中不存在的数据
    res = client.upsert(collection_name='demo_v2', data=data, partition_name='partitionA')
    print(res)
    # {'upsert_count': 10}


    # 删除数据
    # res = client.delete(collection_name='demo_v2', filter="id in [12,5,6]")
    # print(res)
    # print("删除成功！")
    # {'delete_count': 3}


def query_operation(client):
    """
    milvus简单查询
    :param client:
    :return:
    """
    # 1. 单向量搜索
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104]],
        limit=2,
        search_params={"metric_type":"IP"},
        output_fields=["id","vector"]
    )
    # print("单向量搜索结果：",res)
    # data: [
    # "[
    #   {'id': 2, 'distance': 1.239823818206787, 'entity': {'id': 2, 'vector': [-0.8864122629165649, 0.9260170459747314, 0.8013269901275635, 0.6383943557739258, 0.7563037276268005]}},
    #   {'id': 6, 'distance': 1.1964739561080933, 'entity': {'id': 6, 'vector': [0.9363031983375549, 0.030699901282787323, 0.8365910053253174, 0.7823840379714966, 0.26252222061157227]}}
    #   ]"
    # ]

    # 2. 多向量搜索
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104],
              [0.3172005263489739, 0.9719044792798428, -0.36981146090600725, -0.4860894583077995, 0.95791889146345]],
        limit=2,
        search_params={"metric_type": "IP"},
        output_fields=["id", "vector"]
    )
    # print("多向量搜索结果：", res)
    # data: [
    #   "[
    #       {'id': 2, 'distance': 1.239823818206787, 'entity': {'vector': [-0.8864122629165649, 0.9260170459747314, 0.8013269901275635, 0.6383943557739258, 0.7563037276268005], 'id': 2}},
    #       {'id': 6, 'distance': 1.1964739561080933, 'entity': {'vector': [0.9363031983375549, 0.030699901282787323, 0.8365910053253174, 0.7823840379714966, 0.26252222061157227], 'id': 6}}
    #    ]",
    #   "[
    #       {'id': 16, 'distance': 0.8774394989013672, 'entity': {'vector': [0.6285586357116699, 0.538906455039978, -0.31633663177490234, 0.2203627973794937, 0.15077051520347595], 'id': 16}},
    #       {'id': 1, 'distance': 0.8733627796173096, 'entity': {'vector': [0.4762662351131439, -0.694250226020813, -0.4490002691745758, -0.6286965608596802, 0.9660395979881287], 'id': 1}}
    #   ]"
    #   ]

    # 3. 分区搜索
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104]],
        limit=2,
        search_params={"metric_type": "IP"},
        output_fields=["id", "vector"],
        partition_names=["partitionA"]
    )
    # print("分区搜索结果：", res)

    # 4. 指定字段
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104]],
        limit=2,
        search_params={"metric_type": "IP"},
        output_fields=["vector","color"]
    )
    # print("指定字段结果：", res)

    # 5. 过滤搜索
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104]],
        limit=10,
        search_params={"metric_type": "IP"},
        output_fields=["vector", "color"],
        partition_names=["partitionA"],
        filter = 'color like "red%"'
    )
    # print("过滤搜索结果：", res)
    # print("过滤搜索结果数量：", len(res))

    # 6. 范围搜索
    # 应用场景：用到推荐系统中。
    search_params = {
        "metric_type": "IP",
        "params": {
            "radius":0.8,
            "range_filter":1
        }
    }
    res = client.search(
        collection_name='demo_v2',
        data=[[0.19886812562848388, 0.06023560599112088, 0.6976963061752597, 0.2614474506242501, 0.838729485096104]],
        limit=10,
        search_params = search_params,
        output_fields=["vector", "color"]
    )

    print("范围搜索结果：", res)


def complex_query(client):
    # # 定义schema

    schema = client.create_schema(enable_dynamic_field=False)
    schema.add_field(field_name='film_id', datatype=DataType.INT64, is_primary=True)
    schema.add_field(field_name='filmVector', datatype=DataType.FLOAT_VECTOR, dim=5) # 向量字段
    schema.add_field(field_name="posterVector", datatype=DataType.FLOAT_VECTOR, dim=5) # 向量字段
    # #
    # 定义索引
    index_params = client.prepare_index_params()
    index_params.add_index(field_name='filmVector', index_type="IVF_FLAT",
                           metric_type="L2", params={"nlist": 128})
    index_params.add_index(field_name='posterVector', index_type="",
                           metric_type="COSINE")

    # 创建集合
    client.create_collection(collection_name='demo_v3', schema=schema, index_params=index_params)

    # 向量库中插入实体
    entities = []
    for  _ in range(1000):
        # 构造实体
        film_id = random.randint(1, 10000)
        film_vector = [random.random() for _ in range(5)]
        poster_vector = [random.random() for _ in range(5)]
        entity = {"film_id": film_id, "filmVector": film_vector, "posterVector": poster_vector}
        entities.append(entity)

    client.insert(collection_name='demo_v3', data=entities)

    # 多向量查询（注意和批量向量查询不同）
    # 多向量搜索使用 hybrid_search() API 在一次调用中执行多个 ANN 搜索请求。每个 AnnSearchRequest 代表特定矢量场上的单个搜索请求。
    # 示例创建两个 AnnSearchRequest 实例以对两个向量字段执行单独的相似性搜索。
    # 创建多搜索请求 filmVector
    query_filmVector = [[0.8896863042430693, 0.370613100114602, 0.23779315077113428, 0.38227915951132996, 0.5997064603128835]]
    dense_search_params = {"data": query_filmVector,
                           "anns_field": "filmVector",# 该参数值必须与集合模式中使用的值相同。
                           "param": {"metric_type": "L2", "nprobe": 10},# nprobe代表访问簇的数量
                           "limit": 5}
    request_1 = AnnSearchRequest(**dense_search_params)

    # 创建多搜索请求 posterVector
    query_posterVector = [[0.02550758562349764, 0.006085637357292062, 0.5325251250159071, 0.7676432650114147, 0.5521074424751443]]
    sparse_search_params = {"data": query_posterVector,
                            "anns_field": "posterVector",
                            # 该参数值必须与集合模式中使用的值相同。
                            "param": {"metric_type": "COSINE"},
                            "limit": 6
                            }
    request_2 = AnnSearchRequest(**sparse_search_params)

    reqs = [request_1, request_2]

    # 100表示k，rrfranker公式中的常数量k，默认60
    ranker = RRFRanker(100)
    # 每一个权重都是 [0,1]范围
    # ranker = WeightedRanker(0.8, 0.3)

    res = client.hybrid_search(
        collection_name="demo_v3",
        reqs=reqs,
        ranker=ranker,
        limit=2
    )
    for hits in res:
        print("TopK results:")
        for hit in hits:
            print(hit)


if __name__ == '__main__':
    client = demo01()
    # demo02(client)
    # operate_entity(client)
    # query_operation(client)
    complex_query(client)