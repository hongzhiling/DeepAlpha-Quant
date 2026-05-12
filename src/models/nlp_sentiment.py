"""NLP情感分析模块
===============

基于预训练模型的新闻情感分析。

章节关联：第4章 - NLP新闻情绪分析

核心功能：
- 新闻情感分析
- 文本分类
- 情绪量化"""

from transformers import pipeline
from src.utils.logger import get_logger

logger = get_logger()

class SentimentAnalyzer:
    """情感分析器

    使用预训练模型进行新闻情感分析"""

    def __init__(self):
        self.analyzer = pipeline("sentiment-analysis", model="uer/roberta-base-finetuned-dianping-chinese")

    def analyze(self, text):
        """分析文本情感"""
        try:
            result = self.analyzer(text)[0]
            label = result['label']
            score = result['score']

            # 转换为数值
            if label == 'positive':
                return score
            elif label == 'negative':
                return -score
            else:
                return 0
        except Exception as e:
            logger.error(f"情感分析失败: {e}")
            return 0
