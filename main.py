#!/usr/bin/env python3
"""
入院记录CSP逻辑验证器 - 便捷入口

用法:
    python main.py validate --input data/mock_admission_records.csv
    python main.py serve --port 5000
    python main.py --help
"""
import sys
from pathlib import Path

# 将项目根目录添加到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入并执行 CLI
from src.cli import cli

if __name__ == '__main__':
    cli()
