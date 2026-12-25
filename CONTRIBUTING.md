# 🤝 贡献指南 (Contributing Guide)

欢迎参与 **DeepAlpha-Quant** 项目！我们非常欢迎任何形式的贡献，包括但不限于：

- 🐛 报告 bug
- ✨ 提交新功能建议
- 📝 完善文档
- 💻 提交代码 PR
- 🧪 添加测试用例
- 📊 分享使用案例和回测结果

---

## 📋 贡献流程

### 1. Fork 仓库

首先，点击 GitHub 页面右上角的 **Fork** 按钮，将项目 fork 到您的个人仓库。

### 2. 克隆到本地

```bash
git clone https://github.com/your-username/DeepAlpha-Quant.git
cd DeepAlpha-Quant
```

### 3. 创建分支

创建一个新的功能分支：

```bash
git checkout -b feature/your-feature-name
```

分支命名规范：
- `feature/xxx` - 新功能
- `fix/xxx` - bug 修复
- `docs/xxx` - 文档更新
- `refactor/xxx` - 代码重构

### 4. 开发和测试

在本地进行开发，并确保：

1. ✅ 代码符合项目风格规范（flake8 + black）
2. ✅ 通过所有现有测试：`pytest tests/ -v`
3. ✅ 添加必要的新测试用例
4. ✅ 更新相关文档

### 5. 提交代码

```bash
git add .
git commit -m "feat: 添加新功能描述"
```

提交信息规范（遵循 [Conventional Commits](https://www.conventionalcommits.org/)）：
- `feat:` - 新功能
- `fix:` - bug 修复
- `docs:` - 文档更新
- `refactor:` - 代码重构
- `test:` - 测试相关
- `chore:` - 构建/工具相关

### 6. 推送分支

```bash
git push origin feature/your-feature-name
```

### 7. 提交 Pull Request

在 GitHub 上打开 Pull Request，目标分支为 `main`，并：
- 清晰描述您的更改内容
- 关联相关的 Issue（如适用）
- 确保 CI 检查全部通过

---

## 📝 代码规范

### Python 风格指南

- 遵循 **PEP 8** 规范
- 使用 **4 空格** 缩进
- 行长度不超过 **120 字符**
- 使用类型提示（Type Hints）
- 函数和类要有文档字符串（Docstring）

### 命名规范

- **模块/文件**: snake_case（全小写，下划线分隔）
- **类**: PascalCase（首字母大写）
- **函数/方法**: snake_case
- **变量**: snake_case
- **常量**: UPPER_CASE

---

## 🧪 测试规范

- 所有新功能必须添加对应的测试用例
- 测试文件放在 `tests/` 目录下
- 测试文件名格式：`test_xxx.py`
- 使用 **pytest** 测试框架

运行测试：
```bash
pytest tests/ -v
```

---

## 📄 文档规范

- 代码变更时同步更新相关文档
- API 文档使用 **Google 风格** 的 docstring
- 用户文档放在 `docs/` 目录下

---

## 🐛 报告 Bug

如果您发现了 bug，请：

1. 首先使用 **Bug 报告模板** 创建 Issue
2. 包含完整的复现步骤和错误日志
3. 说明您的环境信息（OS、Python版本等）

---

## ✨ 功能建议

欢迎提出新功能建议！请使用 **功能建议模板** 创建 Issue，描述：

- 功能的用途和价值
- 使用场景
- 预期行为

---

## 📬 沟通方式

- **Issue**: 报告 bug、提出功能建议
- **Pull Request**: 提交代码变更
- **项目主页**: [https://github.com/hongzhiling/DeepAlpha-Quant](https://github.com/hongzhiling/DeepAlpha-Quant)

---

## 📜 许可证

通过参与本项目，您同意您的贡献将遵循项目的非商业许可协议发布。

---

感谢您的贡献！🎉

**DeepAlpha-Quant Team**