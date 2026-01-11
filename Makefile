.PHONY: help install dev test run clean


install:  ## 安装项目依赖
	@echo "📦 安装依赖..."
	uv sync

dev: 
	@echo "🚀 启动开发服务器..."
	uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload