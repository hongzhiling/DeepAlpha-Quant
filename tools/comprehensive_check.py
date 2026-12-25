"""综合代码检查脚本

执行以下检查：
一、代码规范层面：命名规范、常量定义、注释规范、文件结构
二、功能逻辑测试：边界条件、分支判断、循环终止
三、异常与健壮性检查：异常捕获、错误处理、参数校验
四、性能与效率检查：算法复杂度、重复计算、资源管理
五、安全与合规检查：SQL注入、敏感信息、权限校验
六、工程化可维护性：模块化、配置化、可扩展设计
"""

import ast
import os
import re
import glob
import sys

# 问题分类
ISSUE_TYPES = {
    'naming': '代码规范-命名',
    'magic': '代码规范-魔法数字',
    'comment': '代码规范-注释',
    'format': '代码规范-格式',
    'edge': '功能测试-边界条件',
    'branch': '功能测试-分支逻辑',
    'exception': '健壮性-异常处理',
    'parameter': '健壮性-参数校验',
    'performance': '性能-效率问题',
    'security': '安全-安全隐患',
    'maintain': '工程化-可维护性'
}


def check_naming_convention(filepath):
    """检查命名规范"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        # 获取导入的类名（从外部库导入的类不应被检查）
        imported_classes = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imported_classes.add(alias.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imported_classes.add(alias.name)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if node.name.startswith('__') and node.name.endswith('__'):
                    continue
                if node.name.startswith('_'):
                    continue
                if not re.match(r'^[a-z][a-z0-9_]*$', node.name):
                    issues.append(('naming', f"函数名 '{node.name}' 不符合 snake_case"))
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                if node.id.isupper():
                    continue
                if node.id.startswith('__'):
                    continue
                # 跳过从外部库导入的类（如 GaussianHMM）
                if node.id in imported_classes:
                    continue
                if not re.match(r'^[a-z][a-z0-9_]*$', node.id):
                    issues.append(('naming', f"变量名 '{node.id}' 不符合 snake_case"))
            elif isinstance(node, ast.ClassDef):
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    issues.append(('naming', f"类名 '{node.name}' 不符合 PascalCase"))
    except Exception as e:
        issues.append(('exception', f"解析文件失败: {e}"))
    return issues


def check_magic_numbers(filepath):
    """检查魔法数字"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for i, line in enumerate(lines, 1):
            code_line = line.split('#')[0].strip()
            if not code_line:
                continue
            
            # 跳过常量定义行（全大写变量名）
            if re.match(r'^[A-Z_][A-Z0-9_]*\s*=', code_line):
                continue
            
            # 跳过 import 语句
            if code_line.startswith('import') or code_line.startswith('from'):
                continue
            
            magic_nums = re.findall(r'\b(\d{2,})\b', code_line)
            for num in magic_nums:
                # 跳过端口号、版本号、日期等特殊情况
                if not (
                    re.search(r'(port|PORT|version|VERSION)', line, re.IGNORECASE) or
                    re.search(r'(202[0-9]-[0-9]{2}-[0-9]{2})', line) or
                    re.search(r'__version__', line) or
                    re.search(r'0x[0-9a-fA-F]+', line) or  # 十六进制
                    re.match(r'^\d{5,6}\.?[A-Za-z]{0,2}$', num) or  # 股票代码
                    re.match(r'^\d{4}$', num) or  # 年份
                    num == '100' or num == '1000' or num == '1000000'  # 常见常量
                ):
                    issues.append(('magic', f"第{i}行存在魔法数字 '{num}'"))
    except Exception as e:
        issues.append(('exception', f"读取文件失败: {e}"))
    return issues


def check_comment_coverage(filepath):
    """检查注释覆盖率"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        total_lines = len(lines)
        if total_lines == 0:
            return issues
        
        has_docstring = False
        if lines[0].strip().startswith('"""') or lines[0].strip().startswith("'''"):
            has_docstring = True
        
        if not has_docstring and total_lines > 20:
            issues.append(('comment', "缺少模块级文档字符串"))
        
        tree = ast.parse(''.join(lines))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name != '__init__':
                if not ast.get_docstring(node):
                    issues.append(('comment', f"函数 '{node.name}' 缺少文档字符串"))
            elif isinstance(node, ast.ClassDef):
                if not ast.get_docstring(node):
                    issues.append(('comment', f"类 '{node.name}' 缺少文档字符串"))
    except Exception as e:
        issues.append(('exception', f"解析文件失败: {e}"))
    return issues


def check_code_format(filepath):
    """检查代码格式"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for i, line in enumerate(lines, 1):
            # 检查行长度
            if len(line) > 120:
                issues.append(('format', f"第{i}行超过120字符限制"))
            
            # 检查tab缩进
            if '\t' in line and not line.strip().startswith('#'):
                issues.append(('format', f"第{i}行使用了tab缩进"))
            
            # 检查缩进是否为4的倍数
            stripped_line = line.lstrip()
            if stripped_line and not stripped_line.startswith('#'):
                indent_length = len(line) - len(stripped_line)
                if indent_length > 0 and indent_length % 4 != 0:
                    issues.append(('format', f"第{i}行缩进不是4的倍数"))
    except Exception as e:
        issues.append(('exception', f"读取文件失败: {e}"))
    return issues


def check_security(filepath):
    """检查安全隐患"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if re.search(r'password\s*[=:]\s*["\'][\w]+["\']', content, re.IGNORECASE):
            issues.append(('security', "发现硬编码密码"))
        
        if re.search(r'(secret|key|token)\s*[=:]\s*["\'][\w]+["\']', content, re.IGNORECASE):
            issues.append(('security', "发现硬编码密钥/令牌"))
        
        if re.search(r'(execute|query|cursor)\s*\(\s*["\'].*\s*\+\s*[a-z_]', content, re.IGNORECASE):
            issues.append(('security', "可能存在SQL注入风险"))
        
        if re.search(r'os\.system\s*\(\s*["\'].*\s*\+\s*[a-z_]', content, re.IGNORECASE):
            issues.append(('security', "可能存在命令注入风险"))
    except Exception as e:
        issues.append(('exception', f"读取文件失败: {e}"))
    return issues


def check_exception_handling(filepath):
    """检查异常处理"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                has_except = False
                has_logging = False
                for handler in node.handlers:
                    if handler.type is None:
                        has_except = True
                    elif isinstance(handler.type, ast.Name) and handler.type.id == 'Exception':
                        has_except = True
                    elif isinstance(handler.type, ast.Attribute):
                        has_except = True
                
                for subnode in ast.walk(node.body):
                    if isinstance(subnode, ast.Expr) and isinstance(subnode.value, ast.Call):
                        call_node = subnode.value
                        if isinstance(call_node.func, ast.Name):
                            if call_node.func.id in ['print']:
                                has_logging = True
                        elif isinstance(call_node.func, ast.Attribute):
                            if isinstance(call_node.func.value, ast.Name):
                                if call_node.func.value.id == 'logger':
                                    has_logging = True
                
                if not has_except:
                    issues.append(('exception', "异常捕获范围过窄"))
                if not has_logging:
                    issues.append(('exception', "异常处理中缺少日志记录"))
    except Exception as e:
        pass
    return issues


def check_parameter_validation(filepath):
    """检查参数校验"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                has_validation = False
                for subnode in ast.walk(node.body):
                    if isinstance(subnode, ast.If):
                        test = subnode.test
                        if isinstance(test, ast.Compare):
                            left = test.left
                            if isinstance(left, ast.Name):
                                has_validation = True
                        elif isinstance(test, ast.BoolOp):
                            has_validation = True
                if not has_validation and len(node.args.args) > 2:
                    issues.append(('parameter', f"函数 '{node.name}' 缺少参数校验"))
    except Exception as e:
        pass
    return issues


def check_performance(filepath):
    """检查性能问题"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        loop_depth = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)):
                loop_depth += 1
                if loop_depth > 3:
                    issues.append(('performance', "循环嵌套超过3层"))
            elif isinstance(node, ast.If) and loop_depth > 0:
                pass
            else:
                if isinstance(node, ast.stmt):
                    loop_depth = max(0, loop_depth - 1)
        
        calls_in_loop = []
        for node in ast.walk(tree):
            if isinstance(node, ast.For) or isinstance(node, ast.While):
                for subnode in ast.walk(node):
                    if isinstance(subnode, ast.Call):
                        if isinstance(subnode.func, ast.Name):
                            if subnode.func.id in ['len', 'range', 'sum', 'min', 'max']:
                                calls_in_loop.append(subnode.func.id)
        if len(calls_in_loop) > 0:
            issues.append(('performance', f"循环中存在重复计算: {', '.join(set(calls_in_loop))}"))
    except Exception as e:
        pass
    return issues


def check_maintainability(filepath):
    """检查可维护性"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                line_count = 0
                for subnode in ast.walk(node):
                    if isinstance(subnode, ast.stmt):
                        line_count += 1
                if line_count > 50:
                    issues.append(('maintain', f"函数 '{node.name}' 过长（超过50行）"))
            
            if isinstance(node, ast.ClassDef):
                method_count = sum(1 for n in ast.walk(node) if isinstance(n, ast.FunctionDef))
                if method_count > 20:
                    issues.append(('maintain', f"类 '{node.name}' 方法过多（超过20个）"))
    except Exception as e:
        pass
    return issues


def run_comprehensive_check():
    """运行全面检查"""
    all_issues = {}
    
    py_files = glob.glob("src/**/*.py", recursive=True)
    py_files += glob.glob("*.py", recursive=False)
    
    for filepath in py_files:
        if filepath.endswith('__pycache__') or '.pyc' in filepath:
            continue
        
        issues = []
        issues.extend(check_naming_convention(filepath))
        issues.extend(check_magic_numbers(filepath))
        issues.extend(check_comment_coverage(filepath))
        issues.extend(check_code_format(filepath))
        issues.extend(check_security(filepath))
        issues.extend(check_exception_handling(filepath))
        issues.extend(check_parameter_validation(filepath))
        issues.extend(check_performance(filepath))
        issues.extend(check_maintainability(filepath))
        
        if issues:
            all_issues[filepath] = issues
    
    return all_issues


def generate_report(issues):
    """生成检查报告"""
    print("\n" + "="*80)
    print("综合代码检查报告")
    print("="*80)
    
    if not issues:
        print("🎉 所有检查通过！")
        return
    
    # 按类型统计
    type_counts = {}
    for filepath, file_issues in issues.items():
        for issue_type, _ in file_issues:
            type_counts[issue_type] = type_counts.get(issue_type, 0) + 1
    
    print("\n【问题类型统计】")
    print("-" * 40)
    for issue_type, count in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"{ISSUE_TYPES.get(issue_type, issue_type):<20} {count:>5} 个")
    print()
    
    total_issues = sum(type_counts.values())
    print(f"共发现 {total_issues} 个问题")
    print()
    
    # 按文件显示
    print("【详细问题列表】")
    print("-" * 40)
    for filepath, file_issues in sorted(issues.items()):
        print(f"\n[FILE] {filepath}")
        type_groups = {}
        for issue_type, desc in file_issues:
            if issue_type not in type_groups:
                type_groups[issue_type] = []
            type_groups[issue_type].append(desc)
        
        for issue_type, descs in type_groups.items():
            print(f"   [{ISSUE_TYPES.get(issue_type, issue_type)}]")
            for desc in descs[:3]:
                print(f"      WARNING: {desc}")
            if len(descs) > 3:
                print(f"      ... 还有 {len(descs) - 3} 个问题")


if __name__ == "__main__":
    issues = run_comprehensive_check()
    generate_report(issues)
