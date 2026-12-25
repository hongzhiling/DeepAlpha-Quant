# 使用本地 Python 轻量镜像 docker pull python:3.10-slim
FROM python:3.10-slim

# 设置网络超时和重试次数
ENV PIP_DEFAULT_TIMEOUT=100
ENV PIP_MAX_RETRIES=5

# 设置环境变量，防止 Python 缓冲 stdout 和生成 .pyc 文件
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEEPALPHA_MODE=PAPER

# # 设置环境变量，防止 Python 缓冲 stdout 和生成 .pyc 文件
# ENV PYTHONDONTWRITEBYTECODE 1
# ENV PYTHONUNBUFFERED 1
# ENV DEEPALPHA_MODE PAPER

# 设置工作目录
WORKDIR /app

# 安装系统依赖 (gcc 等用于编译某些 python 库)
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     gcc \
#     g++ \
#     && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    wget \
    && rm -rf /var/lib/apt/lists/*


# 复制依赖文件并使用国内清华源加速安装
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 将当前目录下的所有代码复制到容器中
COPY . /app/

# 暴露 Streamlit Dashboard 的默认端口
EXPOSE 8501

# 设置容器启动时的默认命令 (启动管理工具面板)
CMD ["streamlit", "run", "src/dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]

