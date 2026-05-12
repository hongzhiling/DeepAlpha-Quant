"""报告生成模块
============

生成策略评估报告。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- HTML报告生成
- 指标展示
- 图表集成"""

class HTMLReporter:
    """HTML报告生成器

    生成策略评估HTML报告"""
    
    def __init__(self, history_df=None):
        """
        初始化
        
        Args:
            history_df: pd.DataFrame - 历史数据（可选）
        """
        self.history_df = history_df
    
    def generate(self, filename):
        """生成HTML报告并保存到文件
        
        Args:
            filename: str - 输出文件名
        """
        from src.evaluation.metrics import compute_all_metrics
        
        # 如果有历史数据，计算指标
        if self.history_df is not None and not self.history_df.empty:
            metrics = compute_all_metrics(self.history_df['total_value'])
        else:
            metrics = {'total_return': 0.0, 'max_drawdown': 0.0, 'sharpe_ratio': 0.0}
        
        html = '<!DOCTYPE html>\n<html>\n<head>\n'
        html += '<title>策略评估报告</title>\n'
        html += '<style>\n'
        html += 'body { font-family: Arial; padding: 20px; }\n'
        html += 'h1 { color: #2c3e50; }\n'
        html += '.metric { margin: 10px 0; }\n'
        html += '.label { display: inline-block; width: 150px; font-weight: bold; }\n'
        html += '.value { color: #3498db; }\n'
        html += '</style>\n</head>\n<body>\n'
        html += '<h1>策略评估报告</h1>\n'

        for key, value in metrics.items():
            html += f'<div class="metric"><span class="label">{key}</span>' \
                 f'<span class="value">{value:.4f}</span></div>\n'

        html += '</body>\n</html>'
        
        # 保存到文件
        import os
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)
    
    def generate_report(self, metrics):
        """生成HTML报告内容"""
        html = '<!DOCTYPE html>\n<html>\n<head>\n'
        html += '<title>策略评估报告</title>\n'
        html += '<style>\n'
        html += 'body { font-family: Arial; padding: 20px; }\n'
        html += 'h1 { color: #2c3e50; }\n'
        html += '.metric { margin: 10px 0; }\n'
        html += '.label { display: inline-block; width: 150px; font-weight: bold; }\n'
        html += '.value { color: #3498db; }\n'
        html += '</style>\n</head>\n<body>\n'
        html += '<h1>策略评估报告</h1>\n'

        for key, value in metrics.items():
            html += f'<div class="metric"><span class="label">{key}</span><span class="value">{value:.4f}</span></div>\n'

        html += '</body>\n</html>'
        return html
