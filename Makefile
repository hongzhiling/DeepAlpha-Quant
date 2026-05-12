.PHONY: install up down start test clean init-db

# 1. 环境安装
install:
	pip install -r requirements.txt

# 2. 启动基础设施
up:
	docker-compose up -d

down:
	docker-compose down

# 3. 初始化数据库
init-db:
	python src/database/init_db.py

# 4. 启动系统
start:
	python main_event_driven.py

dashboard:
	streamlit run src/dashboard/app.py

# 5. 测试与清理
test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf logs/*.log
    