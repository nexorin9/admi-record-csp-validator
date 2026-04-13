"""
Ledger输出测试
测试 src/ledger.py 中的输出格式化功能
"""
import pytest
import sys
import json
import tempfile
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.models import AdmissionRecord, ConstraintViolation
from src.ledger import (
    format_ledger_cli,
    format_ledger_json,
    aggregate_by_constraint,
    aggregate_by_severity,
    aggregate_by_record,
    generate_summary_stats,
    format_violation_description,
    get_severity_info,
    generate_correction_suggestion,
    export_csv_report,
    format_doctor_analysis_cli,
)


# ============================================================
# 辅助函数：创建测试数据
# ============================================================
def create_violation(
    patient_id="V001",
    age=30,
    gender="男",
    main_diagnosis="早孕",
    constraint_name="性别-诊断互斥-男性妊娠",
    severity="critical",
    suggestion="请核实诊断",
    actual_value="性别: 男, 主诊断: 早孕"
):
    """创建测试用ConstraintViolation对象"""
    record = AdmissionRecord(
        patient_id=patient_id,
        age=age,
        gender=gender,
        chief_complaint="...",
        present_illness="...",
        past_history="",
        physical_exam="...",
        auxiliary_exam="",
        main_diagnosis=main_diagnosis,
        secondary_diagnosis="",
        surgery_plan="",
        anesthesia_type="",
        doctor_name="测试医生",
        admission_time="2026-01-01"
    )
    return ConstraintViolation(
        record=record,
        constraint_name=constraint_name,
        constraint_description=f"患者性别为{gender}，但诊断中包含妊娠相关描述",
        severity=severity,
        suggestion=suggestion,
        actual_value=actual_value
    )


# ============================================================
# 聚合函数测试
# ============================================================
class TestAggregateByConstraint:
    """测试 aggregate_by_constraint 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = aggregate_by_constraint([])
        assert result['by_constraint'] == {}
        assert result['by_severity'] == {}
        assert result['total'] == 0

    def test_single_violation(self):
        """单条违规"""
        v = create_violation()
        result = aggregate_by_constraint([v])
        assert result['by_constraint']['性别-诊断互斥-男性妊娠'] == 1
        assert result['by_severity']['critical'] == 1
        assert result['total'] == 1

    def test_multiple_violations(self):
        """多条违规"""
        violations = [
            create_violation(patient_id="V001", constraint_name="约束A", severity="critical"),
            create_violation(patient_id="V002", constraint_name="约束A", severity="critical"),
            create_violation(patient_id="V003", constraint_name="约束B", severity="warning"),
        ]
        result = aggregate_by_constraint(violations)
        assert result['by_constraint']['约束A'] == 2
        assert result['by_constraint']['约束B'] == 1
        assert result['by_severity']['critical'] == 2
        assert result['by_severity']['warning'] == 1


class TestAggregateBySeverity:
    """测试 aggregate_by_severity 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = aggregate_by_severity([])
        assert result == {}

    def test_all_severities(self):
        """所有严重程度"""
        violations = [
            create_violation(patient_id="V001", severity="critical"),
            create_violation(patient_id="V002", severity="warning"),
            create_violation(patient_id="V003", severity="info"),
        ]
        result = aggregate_by_severity(violations)
        assert 'critical' in result
        assert 'warning' in result
        assert 'info' in result

    def test_grouped_by_patient(self):
        """按患者分组"""
        violations = [
            create_violation(patient_id="V001", severity="critical"),
            create_violation(patient_id="V001", severity="warning"),
            create_violation(patient_id="V002", severity="info"),
        ]
        result = aggregate_by_severity(violations)
        assert 'V001' in result['critical']
        assert 'V001' in result['warning']
        assert 'V002' in result['info']


class TestAggregateByRecord:
    """测试 aggregate_by_record 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = aggregate_by_record([])
        assert result == {}

    def test_single_record(self):
        """单条记录"""
        v = create_violation(patient_id="V001")
        result = aggregate_by_record([v])
        assert 'V001' in result
        assert len(result['V001']) == 1

    def test_multiple_violations_per_record(self):
        """同一患者多条违规"""
        violations = [
            create_violation(patient_id="V001", constraint_name="约束A"),
            create_violation(patient_id="V001", constraint_name="约束B"),
            create_violation(patient_id="V002", constraint_name="约束A"),
        ]
        result = aggregate_by_record(violations)
        assert len(result['V001']) == 2
        assert len(result['V002']) == 1


# ============================================================
# 生成摘要统计测试
# ============================================================
class TestGenerateSummaryStats:
    """测试 generate_summary_stats 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = generate_summary_stats([], 10)
        assert result['total_records'] == 10
        assert result['records_with_violations'] == 0
        assert result['clean_records'] == 10
        assert result['violation_rate'] == 0

    def test_with_violations(self):
        """有违规"""
        violations = [
            create_violation(patient_id="V001"),
            create_violation(patient_id="V002"),
        ]
        result = generate_summary_stats(violations, 5)
        assert result['total_records'] == 5
        assert result['records_with_violations'] == 2
        assert result['clean_records'] == 3
        assert result['violation_rate'] == 40.0


# ============================================================
# 格式函数测试
# ============================================================
class TestFormatLedgerCLI:
    """测试 format_ledger_cli 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = format_ledger_cli([])
        assert "Ledger报告" in result
        assert "无违反记录" in result

    def test_with_violations(self):
        """有违规"""
        v = create_violation()
        result = format_ledger_cli([v])
        assert "Ledger报告" in result
        assert "V001" in result
        assert "性别-诊断互斥" in result


class TestFormatLedgerJSON:
    """测试 format_ledger_json 函数"""

    def test_empty_violations(self):
        """空违规列表"""
        result = format_ledger_json([])
        data = json.loads(result)
        assert data['summary']['total_violations'] == 0
        assert data['violations'] == []

    def test_with_violations(self):
        """有违规"""
        v = create_violation()
        result = format_ledger_json([v])
        data = json.loads(result)
        assert data['summary']['total_violations'] == 1
        assert len(data['violations']) == 1
        assert data['violations'][0]['patient_id'] == "V001"

    def test_include_details_option(self):
        """include_details参数"""
        v = create_violation()
        result_full = format_ledger_json([v], include_details=True)
        result_simple = format_ledger_json([v], include_details=False)
        data_full = json.loads(result_full)
        data_simple = json.loads(result_simple)
        # 有details时应包含更多字段
        assert 'expected' in data_full['violations'][0]
        assert 'actual' in data_full['violations'][0]


class TestFormatViolationDescription:
    """测试 format_violation_description 函数"""

    def test_basic_description(self):
        """基本描述格式"""
        v = create_violation()
        result = format_violation_description(v, 1, 10)
        assert "V001" in result
        assert "第1条记录" in result
        assert "共10条" in result
        assert "早孕" in result


# ============================================================
# 严重程度相关测试
# ============================================================
class TestGetSeverityInfo:
    """测试 get_severity_info 函数"""

    def test_critical_severity(self):
        """严重级别"""
        info = get_severity_info('critical')
        assert info['label'] == '严重'
        assert info['color'] == '#dc3545'
        assert info['marker'] == '🔴'

    def test_warning_severity(self):
        """警告级别"""
        info = get_severity_info('warning')
        assert info['label'] == '警告'
        assert info['color'] == '#ffc107'
        assert info['marker'] == '🟡'

    def test_info_severity(self):
        """提示级别"""
        info = get_severity_info('info')
        assert info['label'] == '提示'
        assert info['color'] == '#17a2b8'
        assert info['marker'] == '🔵'

    def test_unknown_severity(self):
        """未知级别"""
        info = get_severity_info('unknown')
        assert info['label'] == '未知'


class TestGenerateCorrectionSuggestion:
    """测试 generate_correction_suggestion 函数"""

    def test_basic_suggestion(self):
        """基本建议"""
        v = create_violation(
            constraint_name="性别-诊断互斥-男性妊娠",
            suggestion="请核实诊断"
        )
        result = generate_correction_suggestion(v)
        assert "请核实诊断" in result


# ============================================================
# CSV导出测试
# ============================================================
class TestExportCSVReport:
    """测试 export_csv_report 函数"""

    def setup_method(self):
        """创建临时目录"""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """清理临时文件"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_export_empty_violations(self):
        """导出空违规列表"""
        output_path = os.path.join(self.temp_dir, "empty.csv")
        export_csv_report([], output_path)
        assert os.path.exists(output_path)
        with open(output_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            assert 'patient_id' in content

    def test_export_with_violations(self):
        """导出让规列表"""
        v = create_violation()
        output_path = os.path.join(self.temp_dir, "violations.csv")
        export_csv_report([v], output_path)
        assert os.path.exists(output_path)
        with open(output_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            assert 'V001' in content
            assert '性别-诊断互斥' in content


# ============================================================
# 医师分析测试
# ============================================================
class TestFormatDoctorAnalysisCLI:
    """测试 format_doctor_analysis_cli 函数"""

    def test_empty_stats(self):
        """空统计"""
        result = format_doctor_analysis_cli({}, {})
        assert "医师/科室聚合分析" in result

    def test_with_stats(self):
        """有统计数据"""
        doctor_stats = {
            '刘洋': {
                'doctor_name': '刘洋',
                'department': '骨科',
                'total_violations': 5,
                'patients_with_violations': 3,
                'total_patients': 10,
                'violation_rate': 30.0,
                'violation_types': {'约束A': 3, '约束B': 2},
                'top_violation_types': [{'constraint_name': '约束A', 'count': 3}]
            }
        }
        department_stats = {
            '骨科': {
                'department': '骨科',
                'total_violations': 5,
                'patients_with_violations': 3,
                'total_patients': 10,
                'violation_rate': 30.0,
                'doctor_count': 1,
                'violation_types': {'约束A': 3, '约束B': 2}
            }
        }
        result = format_doctor_analysis_cli(doctor_stats, department_stats)
        assert "医师/科室聚合分析" in result
        assert "刘洋" in result
        assert "骨科" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
