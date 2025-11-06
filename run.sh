#!/bin/bash

# System Resource Monitor 실행 스크립트

echo "System Resource Monitor"
echo "======================="
echo ""

# Python 버전 확인
python_version=$(python3 --version 2>&1)
echo "Python version: $python_version"
echo ""

# 의존성 확인
echo "Checking dependencies..."
if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "Error: PyQt5 not installed"
    echo "Please run: pip install -r requirements.txt"
    exit 1
fi

if ! python3 -c "import psutil" 2>/dev/null; then
    echo "Error: psutil not installed"
    echo "Please run: pip install -r requirements.txt"
    exit 1
fi

if ! python3 -c "import pyqtgraph" 2>/dev/null; then
    echo "Error: pyqtgraph not installed"
    echo "Please run: pip install -r requirements.txt"
    exit 1
fi

echo "All dependencies are installed!"
echo ""
echo "Starting System Resource Monitor..."
echo ""

# 메인 애플리케이션 실행
python3 main.py
