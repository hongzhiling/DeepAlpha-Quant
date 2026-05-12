"""PDF报告生成模块
===============

生成策略评估PDF报告。

章节关联：第8章 - 回测引擎与评估指标

核心功能：
- 生成PDF报告
- 图表插入
- 格式化输出"""

from fpdf import FPDF
import pandas as pd

class PDFReporter:
    """PDF报告生成器

    生成策略评估报告"""

    def __init__(self, history_df=None, strategy_name="策略评估"):
        """
        初始化
        
        Args:
            history_df: pd.DataFrame - 历史数据（可选）
            strategy_name: str - 策略名称
        """
        self.pdf = FPDF()
        self.history_df = history_df
        self.strategy_name = strategy_name

    def generate(self, filename='report.pdf'):
        """生成报告并保存到文件
        
        Args:
            filename: str - 输出文件名
        """
        from src.evaluation.metrics import compute_all_metrics
        
        # 如果有历史数据，计算指标
        if self.history_df is not None and not self.history_df.empty:
            metrics = compute_all_metrics(self.history_df['total_value'])
        else:
            metrics = {'total_return': 0.0, 'max_drawdown': 0.0, 'sharpe_ratio': 0.0}
        
        self.pdf.add_page()

        # 标题（使用英文避免中文编码问题）
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(200, 10, f'{self.strategy_name} - Strategy Evaluation Report', ln=True, align='C')

        # 指标表格
        self.pdf.set_font('Arial', '', 12)
        self.pdf.cell(200, 10, '', ln=True)  # 空行

        for key, value in metrics.items():
            self.pdf.cell(100, 10, key)
            self.pdf.cell(100, 10, f"{value:.4f}", ln=True)

        self.pdf.output(filename)

    def generate_report(self, metrics, output_path='report.pdf'):
        """生成报告"""
        self.pdf.add_page()

        # 标题
        self.pdf.set_font('Arial', 'B', 16)
        self.pdf.cell(200, 10, '策略评估报告', ln=True, align='C')

        # 指标表格
        self.pdf.set_font('Arial', '', 12)
        self.pdf.cell(200, 10, '', ln=True)  # 空行

        for key, value in metrics.items():
            self.pdf.cell(100, 10, key)
            self.pdf.cell(100, 10, f"{value:.4f}", ln=True)

        self.pdf.output(output_path)
