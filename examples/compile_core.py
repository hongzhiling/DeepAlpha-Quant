"""
代码加密与二进制编译工具
========================

将核心 Python 模块编译为 C 语言二进制文件，保护知识产权。

编译目标：
- 授权验证器
- 核心策略
- AI 因子工厂

使用方式：
    python examples/compile_core.py

编译流程：
1. Cython 将 Python 代码翻译为 C 语言
2. 编译器生成平台相关的二进制文件 (.pyd 或 .so)
3. 自动清理中间文件

分发指南：
1. 删除原始 .py 文件
2. 仅保留编译后的二进制文件
3. Python 会自动优先加载二进制文件
"""

import os
import shutil
import sys
from setuptools import setup, Extension
from Cython.Build import cythonize


# 编译目标清单 - 核心保密文件
TARGET_MODULES = [
    "src/utils/license_manager.py",
    "src/strategy/multi_factor_rank.py",
    "src/strategy/hft_ob_derivative.py",
    "src/factors/alphas101.py"
]


def compile_project():
    """执行 Cython 编译流程"""
    print("========== 🔒 DeepAlpha 代码加密编译流水线 ==========")
    
    extensions = []
    for file_path in TARGET_MODULES:
        if not os.path.exists(file_path):
            print(f"⚠️ 跳过不存在的文件: {file_path}")
            continue
        module_name = file_path.replace("/", ".").replace("\\", ".").replace(".py", "")
        extensions.append(Extension(module_name, [file_path]))
    
    if not extensions:
        print("❌ 没有找到需要编译的文件")
        sys.exit(1)
        
    print(f"⚙️ 编译 {len(extensions)} 个核心模块...")
    
    # 执行编译
    setup(
        ext_modules=cythonize(
            extensions,
            compiler_directives={'language_level': "3"},
            build_dir="build_tmp"
        ),
        script_args=["build_ext", "--inplace"]
    )
    
    # 清理中间文件
    print("🧹 清理 C 语言中间文件...")
    for file_path in TARGET_MODULES:
        c_file = file_path.replace(".py", ".c")
        if os.path.exists(c_file):
            os.remove(c_file)
            
    if os.path.exists("build_tmp"):
        shutil.rmtree("build_tmp")
        
    print("\n🎉 编译完成！")
    print("=" * 60)
    print("🛡️ 核心代码已编译为 .so/.pyd 二进制文件")
    print("⚠️ 分发前请删除原始 .py 文件！")
    print("=" * 60)


if __name__ == "__main__":
    compile_project()
