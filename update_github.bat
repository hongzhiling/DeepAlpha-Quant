@echo off
cd /d "d:\新书4\DeepAlpha-Quant"
echo [1/3] 添加所有文件...
git add .
echo [2/3] 提交更改...
git commit -m "Update: 同步最新代码"
echo [3/3] 推送到GitHub...
git push -u origin main
echo 同步完成！
pause