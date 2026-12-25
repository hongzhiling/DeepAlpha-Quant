#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DeepAlpha-Quant 主入口文件

运行方式：
    python manage.py <command> [options]
    
示例：
    python manage.py doctor          # 系统自检
    python manage.py run --mode PAPER  # 启动交易引擎
    python manage.py dashboard       # 启动仪表盘
    python manage.py backtest        # 运行回测
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == '__main__':
    # 调用 scripts/manage_pro.py
    from scripts.manage_pro import main
    main()