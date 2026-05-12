import pytest
from src.microstructure.orderbook import OrderBook

def test_orderbook_basic_operations():
    """测试订单簿基本操作"""
    ob = OrderBook()
    
    # 添加买卖盘数据
    ob.update_bid(10.0, 100)
    ob.update_bid(9.9, 200)
    ob.update_ask(10.1, 150)
    ob.update_ask(10.2, 250)
    
    # 测试盘口数据
    best_bid = ob.get_best_bid()
    best_ask = ob.get_best_ask()
    
    assert best_bid[0] == 10.0
    assert best_bid[1] == 100
    assert best_ask[0] == 10.1
    assert best_ask[1] == 150
    
    # 测试中间价
    mid_price = ob.get_mid_price()
    assert mid_price == (10.0 + 10.1) / 2

def test_orderbook_empty():
    """测试空订单簿"""
    ob = OrderBook()
    
    best_bid = ob.get_best_bid()
    best_ask = ob.get_best_ask()
    
    assert best_bid == (0, 0)
    assert best_ask == (0, 0)
    assert ob.get_mid_price() == 0
