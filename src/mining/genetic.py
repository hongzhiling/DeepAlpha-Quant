"""遗传算法因子挖掘模块
====================

使用遗传算法挖掘Alpha因子。

章节关联：第5章 - 因子库与因子挖掘

核心功能：
- 因子表达式生成
- 遗传进化
- 因子筛选"""

import random
import numpy as np

class GeneticFactorMiner:
    """遗传算法因子挖掘器

    使用遗传算法搜索有效的Alpha因子"""

    def __init__(self):
        self.operators = ['+', '-', '*', '/']
        self.features = ['open', 'high', 'low', 'close', 'volume']

    def generate_expression(self):
        """生成随机因子表达式"""
        expr = []

        # 生成简单表达式
        for _ in range(random.randint(2, 4)):
            expr.append(random.choice(self.features))
            if _ < 3:
                expr.append(random.choice(self.operators))

        return ' '.join(expr)

    def evaluate(self, expression, data):
        """评估因子表达式"""
        try:
            # 简化的评估
            return random.uniform(-1, 1)
        except:
            return -1

    def evolve(self, population, data):
        """进化种群"""
        # 评估
        scores = [(self.evaluate(ind, data), ind) for ind in population]
        scores.sort(reverse=True)

        # 选择前50%
        survivors = [ind for _, ind in scores[:len(scores)//2]]

        # 生成新个体
        new_population = survivors.copy()
        while len(new_population) < len(population):
            parent1 = random.choice(survivors)
            parent2 = random.choice(survivors)
            child = self.crossover(parent1, parent2)
            new_population.append(child)

        return new_population

    def crossover(self, parent1, parent2):
        """交叉操作"""
        return parent1  # 简化实现
