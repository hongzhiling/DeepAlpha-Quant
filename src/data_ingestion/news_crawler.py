"""新闻爬虫模块
============

负责抓取金融新闻和资讯。

章节关联：第3章 - 数据基础设施

核心功能：
- 多源新闻聚合
- 新闻解析
- 数据格式化"""

import requests
from bs4 import BeautifulSoup
from src.utils.logger import get_logger

logger = get_logger()

class NewsCrawler:
    """新闻爬虫

    抓取金融新闻资讯"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def crawl(self, source='sina'):
        """抓取新闻"""
        if source == 'sina':
            return self._crawl_sina()
        elif source == 'eastmoney':
            return self._crawl_eastmoney()
        else:
            return []

    def _crawl_sina(self):
        """抓取新浪财经"""
        url = 'https://finance.sina.com.cn/'
        try:
            response = self.session.get(url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')

            news_list = []
            for item in soup.find_all('a', limit=20):
                title = item.get_text(strip=True)
                if title and len(title) > 5:
                    news_list.append({
                        'title': title,
                        'source': 'sina',
                        'url': item.get('href', '')
                    })

            return news_list
        except Exception as e:
            logger.error(f"新浪财经抓取失败: {e}")
            return []

    def _crawl_eastmoney(self):
        """抓取东方财富"""
        url = 'http://finance.eastmoney.com/'
        try:
            response = self.session.get(url, timeout=10)
            response.encoding = 'utf-8'
            return []
        except Exception as e:
            logger.error(f"东方财富抓取失败: {e}")
            return []
