"""
Flask Web 入口
Flask Web Entry Point
"""
import os
import sys
import json
from pathlib import Path
from flask import Flask, request, jsonify, render_template, send_from_directory

# 添加src目录到路径以支持模块导入
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.loader import load_csv, validate_schema
from src.engine import CSPEngine
from src.ledger import format_ledger_json

app = Flask(__name__,
            template_folder=Path(__file__).parent.parent / 'templates',
            static_folder=Path(__file__).parent.parent / 'static')

# 获取项目根目录
PROJECT_ROOT = Path(__file__).parent.parent


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/health')
def health():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'service': 'admi-record-csp-validator',
        'version': '1.0.0'
    })


@app.route('/validate', methods=['POST'])
def validate():
    """上传CSV并返回验证结果"""
    if 'file' not in request.files:
        return jsonify({'error': '未上传文件'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({'error': '仅支持CSV格式文件'}), 400

    try:
        # 保存上传文件到临时目录
        temp_dir = PROJECT_ROOT / 'data' / 'temp'
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_file = temp_dir / file.filename
        file.save(temp_file)

        # 加载数据
        records, df = load_csv(str(temp_file))

        # 验证schema
        valid, errors = validate_schema(df)
        if not valid:
            # 删除临时文件
            temp_file.unlink()
            return jsonify({'error': 'CSV文件列结构不符合要求: ' + '; '.join(errors)}), 400

        # 执行验证
        engine = CSPEngine()
        result = engine.validate_batch(records)
        violations = result['violations']

        # 删除临时文件
        temp_file.unlink()

        # 返回JSON结果
        ledger_json = format_ledger_json(violations)
        return jsonify(json.loads(ledger_json))

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/report/<path:filename>')
def download_report(filename):
    """下载报告文件"""
    reports_dir = PROJECT_ROOT / 'data'
    return send_from_directory(reports_dir, filename, as_attachment=True)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
