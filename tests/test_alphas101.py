import numpy as np
import pandas as pd
import pytest
from src.factors.alphas101 import Alphas101, alpha001, alpha002, alpha003, alpha004, alpha005

@pytest.fixture
def mock_market_data():
    """构造极端边界测试数据"""
    dates = pd.date_range('20230101', periods=10)
    return pd.DataFrame({
        'Open': np.linspace(10, 20, 10),
        'High': np.linspace(11, 21, 10),
        'Low': np.linspace(9, 19, 10),
        'Close': np.linspace(10.5, 20.5, 10),
        'Volume': np.linspace(1000, 10000, 10),
        'Amount': np.linspace(10000, 200000, 10)
    }, index=dates)

def test_alpha_calculation(mock_market_data):
    """测试 Alpha 因子计算"""
    alpha_engine = Alphas101()
    
    # 测试 alpha001
    result = alpha001(mock_market_data['Open'], mock_market_data['Close'])
    assert len(result) == len(mock_market_data)
    assert not np.any(np.isnan(result))
    
    # 测试 alpha002
    result = alpha002(mock_market_data['High'], mock_market_data['Low'])
    assert len(result) == len(mock_market_data)
    assert not np.any(np.isnan(result))
    
    # 测试 alpha003
    result = alpha003(mock_market_data['Volume'])
    assert len(result) == len(mock_market_data)
    assert not np.any(np.isnan(result))

def test_alpha_engine_robustness(mock_market_data):
    """测试引擎批量计算时是否会因为除以 0 等异常崩溃"""
    mock_market_data.loc[mock_market_data.index[5], 'Volume'] = 0
    
    try:
        # 测试除零保护
        result = alpha003(mock_market_data['Volume'])
    except Exception as e:
        pytest.fail(f"因子计算引擎抛出异常崩溃: {e}")
    
    assert len(result) > 0, "因子计算结果为空"
