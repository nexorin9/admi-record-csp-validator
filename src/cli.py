"""
Click CLI 入口
CLI Entry Point using Click
"""
import click
import sys
from pathlib import Path

# 添加src目录到路径以支持模块导入
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.loader import load_csv, parse_record, validate_schema
from src.engine import CSPEngine
from src.ledger import format_ledger_cli, format_ledger_json, export_html_report


@click.group()
@click.version_option(version='1.0.0', prog_name='admi-record-csp-validator')
def cli():
    """入院记录CSP逻辑验证器

    用约束满足问题（CSP）建模入院记录字段间的逻辑关系，
    批量验证主诊、手术操作、辅助检查、既往史等组合是否满足约束，
    输出不一致Ledger供质控科和医务科整改。
    """
    pass


@cli.command('validate')
@click.option('--input', '-i', 'input_file', required=True, type=click.Path(exists=True),
              help='输入CSV文件路径')
@click.option('--output', '-o', 'output_file', type=click.Path(),
              help='输出文件路径（可选）')
@click.option('--format', '-f', 'output_format',
              type=click.Choice(['cli', 'json', 'html'], case_sensitive=False),
              default='cli', help='输出格式（默认cli）')
@click.option('--summary', '-s', is_flag=True, help='仅显示摘要')
def validate(input_file, output_file, output_format, summary):
    """验证入院记录CSV文件"""
    try:
        # 加载数据
        click.echo(f"正在加载数据: {input_file}")
        records, df = load_csv(input_file)

        # 验证schema
        valid, errors = validate_schema(df)
        if not valid:
            click.echo(f"错误: CSV文件列结构不符合要求: {'; '.join(errors)}", err=True)
            sys.exit(1)

        click.echo(f"已加载 {len(records)} 条入院记录")

        # 执行验证
        click.echo("正在进行CSP约束验证...")
        engine = CSPEngine()
        result = engine.validate_batch(records)
        violations = result['violations']

        click.echo(f"验证完成: 共 {result['total_records']} 条记录, "
                   f"{result['records_with_violations']} 条存在违规, "
                   f"共 {result['total_violations']} 项违规")

        # 输出结果
        if output_format == 'json':
            output = format_ledger_json(violations)
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output)
                click.echo(f"结果已保存到: {output_file}")
            else:
                click.echo(output)
        elif output_format == 'html':
            if not output_file:
                output_file = 'report.html'
            export_html_report(violations, output_file, result['total_records'])
            click.echo(f"HTML报告已保存到: {output_file}")
        else:  # cli format
            output = format_ledger_cli(violations)
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(output)
                click.echo(f"结果已保存到: {output_file}")
            else:
                click.echo(output)

        # 返回状态码
        sys.exit(0)

    except FileNotFoundError:
        click.echo(f"错误: 文件不存在 - {input_file}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)
        sys.exit(1)


@cli.command('serve')
@click.option('--port', '-p', default=5000, type=int, help='监听端口（默认5000）')
@click.option('--host', '-h', default='127.0.0.1', help='监听地址（默认127.0.0.1）')
def serve(port, host):
    """启动Web服务"""
    try:
        from src.web import app
        click.echo(f"正在启动Web服务: http://{host}:{port}")
        app.run(host=host, port=port, debug=False)
    except ImportError as e:
        click.echo(f"错误: 无法导入Web模块 - {str(e)}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)
        sys.exit(1)


@cli.command('examples')
def examples():
    """显示使用示例"""
    example_text = """
=== 入院记录CSP逻辑验证器使用示例 ===

1. 验证CSV文件（默认CLI输出）:
   python -m src.cli validate --input data/mock_admission_records.csv

2. 验证并输出JSON结果:
   python -m src.cli validate --input data/mock_admission_records.csv --format json --output result.json

3. 仅显示摘要:
   python -m src.cli validate --input data/mock_admission_records.csv --summary

4. 启动Web服务:
   python -m src.cli serve --port 5000

5. 验证并生成HTML报告:
   python -m src.cli validate --input data/mock_admission_records.csv --format html --output report.html

=== CSV文件格式要求 ===

CSV文件应包含以下列（支持中文列名）:
- patient_id: 患者ID
- age: 年龄
- gender: 性别（男/女）
- chief_complaint: 主诉
- present_illness: 现病史
- past_history: 既往史
- physical_exam: 体格检查
- auxiliary_exam: 辅助检查
- main_diagnosis: 主诊断
- secondary_diagnosis: 次诊断
- surgery_plan: 手术计划
- anesthesia_type: 麻醉方式
- doctor_name: 医师姓名
- admission_time: 入院时间

=== 约束规则说明 ===

1. 主诊断→必做检查约束
   骨折主诊 → 应有X线/CT检查
   肺炎主诊 → 应有胸片/血常规检查
   心梗主诊 → 应有心肌酶/心电图检查

2. 性别→妇科诊断互斥
   男性 → 不能有妊娠相关诊断
   女性 → 不能有前列腺诊断

3. 年龄→疾病谱约束
   儿童（<14岁）→ 不能有心梗主诊
   老人（>80岁）→ 不能有先天性疾病主诊

4. 主诊断→手术操作匹配
   骨折主诊 → 应有骨科/外科手术
   眼科主诊 → 应有眼科手术

5. 主诊断→既往史一致性
   糖尿病主诊 → 既往史应有糖尿病相关记录

6. 手术操作→麻醉方式约束
   全身麻醉手术 → 应有麻醉记录
"""
    click.echo(example_text)


if __name__ == '__main__':
    cli()
