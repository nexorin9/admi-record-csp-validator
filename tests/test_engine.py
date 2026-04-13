"""
验证引擎测试
测试 src/engine.py 中的 CSPEngine 类
"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.models import AdmissionRecord
from src.engine import CSPEngine, infer_department


# ============================================================
# CSPEngine 测试
# ============================================================
class TestCSPEngine:
    """测试 CSPEngine 类的核心功能"""

    def setup_method(self):
        """每个测试方法前初始化引擎"""
        self.engine = CSPEngine()

    def test_engine_init(self):
        """引擎初始化正确"""
        assert self.engine is not None
        assert len(self.engine.constraints) == 6

    def test_load_constraints(self):
        """加载约束定义"""
        constraints = self.engine.load_constraints()
        assert len(constraints) == 6
        assert all(len(c) == 2 for c in constraints)  # (name, desc)

    def test_get_constraint_summary(self):
        """获取约束摘要"""
        summary = self.engine.get_constraint_summary()
        assert len(summary) == 6
        assert all('name' in s and 'description' in s for s in summary)


class TestValidateRecord:
    """测试 validate_record 方法"""

    def setup_method(self):
        self.engine = CSPEngine()

    def test_validate_normal_record(self):
        """验证正常记录无违规"""
        record = AdmissionRecord(
            patient_id="E001", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = self.engine.validate_record(record)
        # 正常记录无违规
        assert len(violations) == 0

    def test_validate_record_with_violations(self):
        """验证有违规的记录"""
        record = AdmissionRecord(
            patient_id="E002", age=10, gender="男",
            chief_complaint="胸痛", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="急性心肌梗死", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="儿科医生", admission_time="2026-01-01"
        )
        violations = self.engine.validate_record(record)
        assert len(violations) >= 1

        # 检查违规结构
        for v in violations:
            assert hasattr(v, 'record')
            assert hasattr(v, 'constraint_name')
            assert hasattr(v, 'severity')
            assert hasattr(v, 'suggestion')
            assert hasattr(v, 'actual_value')

    def test_validate_record_extracts_actual_value(self):
        """验证实际值提取"""
        record = AdmissionRecord(
            patient_id="E003", age=30, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",  # 缺失检查
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = self.engine.validate_record(record)
        assert len(violations) >= 1

        # 检查实际值格式
        for v in violations:
            assert v.actual_value is not None
            assert len(v.actual_value) > 0


class TestValidateBatch:
    """测试 validate_batch 方法"""

    def setup_method(self):
        self.engine = CSPEngine()

    def test_validate_batch_empty(self):
        """批量验证空列表"""
        result = self.engine.validate_batch([])
        assert result['total_records'] == 0
        assert result['records_with_violations'] == 0
        assert result['total_violations'] == 0
        assert len(result['violations']) == 0

    def test_validate_batch_normal_records(self):
        """批量验证正常记录"""
        records = [
            AdmissionRecord(
                patient_id=f"E_N{i}", age=45, gender="男",
                chief_complaint="外伤", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
                main_diagnosis="左胫骨骨折", secondary_diagnosis="",
                surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
                doctor_name="刘洋", admission_time="2026-01-01"
            )
            for i in range(5)
        ]
        result = self.engine.validate_batch(records)
        assert result['total_records'] == 5
        assert result['records_with_violations'] == 0
        assert result['total_violations'] == 0
        assert result['clean_records'] == 5

    def test_validate_batch_mixed_records(self):
        """批量验证混合记录（有正常和有违规）"""
        records = [
            # 正常记录
            AdmissionRecord(
                patient_id="E_N1", age=45, gender="男",
                chief_complaint="外伤", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
                main_diagnosis="左胫骨骨折", secondary_diagnosis="",
                surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
                doctor_name="刘洋", admission_time="2026-01-01"
            ),
            # 违规记录 - 男性妊娠
            AdmissionRecord(
                patient_id="E_V1", age=30, gender="男",
                chief_complaint="...", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="",
                main_diagnosis="早孕", secondary_diagnosis="",
                surgery_plan="", anesthesia_type="",
                doctor_name="张三", admission_time="2026-01-01"
            ),
        ]
        result = self.engine.validate_batch(records)
        assert result['total_records'] == 2
        assert result['records_with_violations'] == 1
        assert result['total_violations'] >= 1
        assert result['clean_records'] == 1

    def test_validate_batch_statistics(self):
        """批量验证统计数据正确"""
        records = [
            # 正常记录
            AdmissionRecord(
                patient_id="E_N1", age=45, gender="男",
                chief_complaint="外伤", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
                main_diagnosis="左胫骨骨折", secondary_diagnosis="",
                surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
                doctor_name="刘洋", admission_time="2026-01-01"
            ),
            # 违规记录 - 男性妊娠
            AdmissionRecord(
                patient_id="E_V1", age=30, gender="男",
                chief_complaint="...", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="",
                main_diagnosis="早孕", secondary_diagnosis="",
                surgery_plan="", anesthesia_type="",
                doctor_name="张三", admission_time="2026-01-01"
            ),
        ]
        result = self.engine.validate_batch(records)

        # 检查违反类型统计
        assert isinstance(result['violations_by_constraint'], dict)
        assert isinstance(result['violations_by_severity'], dict)

        # 检查严重程度统计
        for severity in result['violations_by_severity']:
            assert severity in ['critical', 'warning', 'info']


class TestAggregateByDoctor:
    """测试 aggregate_by_doctor 方法"""

    def setup_method(self):
        self.engine = CSPEngine()

    def test_aggregate_by_doctor_empty(self):
        """聚合空记录"""
        result = self.engine.aggregate_by_doctor([], [])
        assert result['doctor_stats'] == {}
        assert result['doctor_ranking'] == []
        assert result['department_stats'] == {}

    def test_aggregate_by_doctor_normal(self):
        """聚合正常记录"""
        records = [
            AdmissionRecord(
                patient_id="E001", age=45, gender="男",
                chief_complaint="外伤", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
                main_diagnosis="左胫骨骨折", secondary_diagnosis="",
                surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
                doctor_name="刘洋", admission_time="2026-01-01"
            ),
        ]
        violations = self.engine.validate_batch(records)['violations']

        result = self.engine.aggregate_by_doctor(records, violations)
        assert 'doctor_stats' in result
        assert 'doctor_ranking' in result
        assert 'department_stats' in result
        assert 'high_frequency_violations' in result

    def test_aggregate_by_doctor_with_violations(self):
        """聚合有违规的记录"""
        records = [
            AdmissionRecord(
                patient_id="E_V1", age=30, gender="男",
                chief_complaint="...", present_illness="...", past_history="",
                physical_exam="...", auxiliary_exam="",
                main_diagnosis="早孕", secondary_diagnosis="",
                surgery_plan="", anesthesia_type="",
                doctor_name="张三", admission_time="2026-01-01"
            ),
        ]
        violations = self.engine.validate_batch(records)['violations']

        result = self.engine.aggregate_by_doctor(records, violations)
        assert '张三' in result['doctor_stats']
        assert result['doctor_stats']['张三']['total_violations'] >= 1


class TestInferDepartment:
    """测试 infer_department 函数"""

    def test_orthopedic_department(self):
        """骨科推断"""
        assert infer_department("刘洋") == "骨科"
        assert infer_department("骨科医生A") == "骨科"

    def test_endocrinology_department(self):
        """内分泌科推断"""
        assert infer_department("李娜") == "内分泌科"

    def test_cardiology_department(self):
        """心内科推断"""
        assert infer_department("周海涛") == "心内科"

    def test_respiratory_department(self):
        """呼吸科推断"""
        assert infer_department("陈晓华") == "呼吸科"

    def test_unknown_department(self):
        """未知科室"""
        assert infer_department("") == "未知科室"
        assert infer_department("未知医师") == "其他科室"

    def test_department_keywords(self):
        """科室关键词匹配"""
        assert infer_department("骨科医生B") == "骨科"
        assert infer_department("儿科医生C") == "儿科"
        assert infer_department("眼科医生A") == "眼科"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
