#!/bin/bash

echo "启动API服务..."
uvicorn app.main:app --host 0.0.0.0 --port 8000