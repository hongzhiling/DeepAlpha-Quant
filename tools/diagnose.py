"""
系统诊断工具模块
===============

本模块提供系统自检功能，用于检查：
1. 核心 Python 依赖库是否安装
2. 基础设施服务（Docker 容器）是否正常运行

使用方式：
    python tools/diagnose.py

或通过 CLI 命令：
    python manage.py doctor

诊断内容：
- pandas: 数据分析核心库
- numpy: 数值计算基础库
- torch: 深度学习框架
- loguru: 日志记录库
- docker: Docker 容器管理
- DolphinDB: 时序数据库 (端口 8848)
- Redis: 缓存服务 (端口 6379)
- Neo4j: 图数据库 (端口 7474)
- Milvus: 向量数据库 (端口 19530)
- MLflow: 模型管理 (端口 5000)
"""
import sys
import os
import socket
import importlib

# 1. 强制设置编码为 UTF-8（解决中文路径问题）
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 2. 获取项目根目录（自动向上查找，无需手动配置路径）
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# 3. 将项目根目录添加到 Python 搜索路径，确保模块导入正常
sys.path.insert(0, ROOT_DIR)

# 导入日志模块
from src.utils.logger import get_logger

# 初始化日志记录器
logger = get_logger()


def check_port(host, port, name):
    """
    检查指定主机和端口的连通性
    
    Args:
        host (str): 主机地址（通常为 localhost）
        port (int): 端口号
        name (str): 服务名称（用于日志输出）
    
    Returns:
        bool: 服务是否可达（UP 返回 True，DOWN 返回 False）
    """
    try:
        # 创建 TCP socket 连接
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 设置超时时间为 2 秒
        sock.settimeout(2)
        # 尝试连接目标端口
        result = sock.connect_ex((host, port))
        
        if result == 0:
            # 连接成功，端口开放
            logger.info(f"✅ [Service] {name} ({host}:{port}) is UP")
            return True
        else:
            # 连接失败，端口未开放
            logger.error(f"❌ [Service] {name} ({host}:{port}) is DOWN")
            return False
    except Exception as e:
        # 发生异常（如主机不可达等）
        logger.error(f"❌ [Service] {name} Error: {e}")
        return False


def check_library(lib_name):
    """
    检查指定的 Python 库是否已安装
    
    Args:
        lib_name (str): 库名称（如 'pandas', 'torch'）
    
    Returns:
        bool: 库是否已安装（安装返回 True，缺失返回 False）
    """
    try:
        # 尝试导入库
        importlib.import_module(lib_name)
        logger.info(f"✅ [Library] {lib_name} is installed")
        return True
    except ImportError:
        # 导入失败，库未安装
        logger.warning(f"⚠️ [Library] {lib_name} is MISSING")
        return False


def main():
    """
    系统诊断主函数
    
    执行流程：
    1. 检查核心 Python 依赖库
    2. 检查基础设施服务连通性
    3. 输出诊断结果汇总
    """
    logger.info("=== DeepAlpha-Quant System Diagnosis ===")
    
    # 1. 检查核心 Python 库
    logger.info("--- Checking Core Libraries ---")
    core_libs = ['pandas', 'numpy', 'torch', 'loguru', 'docker']
    for lib in core_libs:
        check_library(lib)
    
    # 2. 检查基础设施服务（通过 Docker 启动的服务）
    # 服务列表：(主机, 端口, 服务名称)
    services = [
        ('localhost', 8848, 'DolphinDB'),   # 时序数据库
        ('localhost', 6379, 'Redis'),        # 缓存服务
        ('localhost', 7474, 'Neo4j'),        # 图数据库（知识图谱）
        ('localhost', 19530, 'Milvus'),      # 向量数据库（特征存储）
        ('localhost', 5000, 'MLflow')        # 模型版本管理
    ]
    
    logger.info("--- Checking Infrastructure ---")
    all_services_up = True
    for host, port, name in services:
        if not check_port(host, port, name):
            all_services_up = False
    
    # 3. 输出诊断结果汇总
    if not all_services_up:
        logger.warning("\n⚠️ 部分服务未启动，请运行以下命令启动：")
        logger.warning("   docker-compose up -d   或   make up")
    else:
        logger.success("\n🎉 系统状态良好，可以启动！")


if __name__ == "__main__":
    """
    脚本入口：执行系统诊断
    """
    main()
