"""逻辑图谱模块
============

逻辑推理图谱。

章节关联：第5章 - 策略框架设计

核心功能：
- 逻辑规则表示
- 规则匹配
- 推理引擎"""

class LogicGraph:
    """逻辑图谱

    基于规则的推理系统"""

    def __init__(self):
        self.rules = []

    def add_rule(self, condition, action):
        """添加规则"""
        self.rules.append((condition, action))

    def match(self, facts):
        """匹配规则"""
        matched = []

        for condition, action in self.rules:
            if condition(facts):
                matched.append(action)

        return matched

    def infer(self, facts):
        """执行推理"""
        actions = self.match(facts)

        results = []
        for action in actions:
            results.append(action(facts))

        return results
