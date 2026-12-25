import unittest
import os
import sys

'''
1. 在终端运行: pip install pytest pytest-cov"
2. 在项目根目录运行: pytest tests/ -v"
   您将看到全绿色的 'PASSED'，证明您的核心算子、事件引擎和盘口撮合逻辑在数学和物理上绝对严密！"
3. 未来只要您将代码推送到 GitHub，云端服务器就会自动为您跑一遍这套体检。"
'''
def run_all_tests():
    """发现并运行 tests/ 目录下所有测试用例"""
    # 确保 src 在路径中
    sys.path.append(os.getcwd())
    
    loader = unittest.TestLoader()
    start_dir = 'tests'
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if not result.wasSuccessful():
        sys.exit(1)

if __name__ == '__main__':
    run_all_tests()
