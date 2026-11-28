# 使用官方Python基础镜像
# `amd64` = x86\_64，普通台式机、Intel/AMD 电脑、绝大多数云服务器（阿里云 / 腾讯云 ECS）
# `arm64`：苹果 M1/M2/M3、树莓派、ARM 云服务器（飞腾、鲲鹏）
# `arm/v7`：老款 32 位 ARM 设备
# 不加 `--platform` 时，Docker 默认用**本机 CPU 架构**拉取镜像，强制指定构建/ 运行镜像的**CPU 架构平台**
# python slim 精简版镜像
FROM --platform=amd64 python:3.10.18-slim

# 设置环境变量
# 关闭 Python 输出缓冲区，日志实时打印。不用等半天才有日志出现。
# 禁止 正常运行 py 文件时，Python 会自动在`__pycache__`文件夹生成`.pyc`缓存；
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# 设置工作目录
# 容器相当于一个操作系统，我们的代码放到/app下。
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    git \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件,复制到**镜像内部**
COPY requirements.txt requirements.txt

# 清理可能的缓存和临时文件
RUN rm -rf /tmp/* ~/.cache/* /root/.cache/* /opt/miniconda3/ 2>/dev/null || true

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade "pip < 24.1" && \
    pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app

# 复制项目文件
# 将dockerfile文件所在目录下的所有文件复制到镜像内部，并指定复制到/app目录下
COPY . .

# # 更改文件所有权
# RUN chown -R app:app /app

# # 切换到非root用户
# USER app

# 暴露端口
EXPOSE 18080

# 启动命令，使用环境变量控制主机和端口
CMD ["sh", "-c", "python app.py"]