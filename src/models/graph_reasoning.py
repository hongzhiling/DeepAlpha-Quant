"""图谱推理模块
============

基于知识图谱的推理引擎。

章节关联：第5章 - 策略框架设计

核心功能：
- 知识图谱构建
- 实体关系推理
- 事件传导分析"""

class GraphReasoningEngine:
    """知识图谱推理引擎

    分析实体之间的关系"""

    def __init__(self):
        self.graph = {}

    def add_relation(self, entity1, entity2, relation):
        """添加关系"""
        if entity1 not in self.graph:
            self.graph[entity1] = []
        self.graph[entity1].append((entity2, relation))

    def find_related_entities(self, entity):
        """查找相关实体"""
        if entity not in self.graph:
            return []

        related = []
        for target, relation in self.graph[entity]:
            related.append(target)

        return related

    def reason(self, entity, event_type):
        """进行推理"""
        related = self.find_related_entities(entity)
        return related
