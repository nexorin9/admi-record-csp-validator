"""
约束定义测试
测试 src/constraints.py 中的所有约束函数
"""
import pytest
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.models import AdmissionRecord
from src.constraints import (
    constraint_main_diagnosis_required_exams,
    constraint_gender_gynecology_exclusive,
    constraint_age_disease_profile,
    constraint_main_diagnosis_surgery_match,
    constraint_main_diagnosis_past_history,
    constraint_surgery_anesthesia_match,
    get_all_constraints,
    validate_single_record,
    _check_diagnosis_keywords,
)


# ============================================================
# 辅助函数测试
# ============================================================
class TestCheckDiagnosisKeywords:
    """测试 _check_diagnosis_keywords 辅助函数"""

    def test_keyword_found_exact(self):
        """测试精确匹配关键词"""
        assert _check_diagnosis_keywords("左胫骨骨折", ["骨折"]) is True

    def test_keyword_found_partial(self):
        """测试部分匹配"""
        # "心肌梗死" 包含 "梗死" 关键词
        assert _check_diagnosis_keywords("急性前壁心肌梗死", ["梗死"]) is True
        # "骨折内固定" 包含 "骨折"
        assert _check_diagnosis_keywords("左胫骨骨折切开复位内固定术", ["骨折"]) is True

    def test_keyword_not_found(self):
        """测试未找到关键词"""
        assert _check_diagnosis_keywords("肺炎", ["骨折"]) is False

    def test_empty_text(self):
        """测试空文本"""
        assert _check_diagnosis_keywords("", ["骨折"]) is False

    def test_none_text(self):
        """测试None文本"""
        assert _check_diagnosis_keywords(None, ["骨折"]) is False

    def test_case_insensitive(self):
        """测试大小写不敏感"""
        assert _check_diagnosis_keywords("骨折", ["Fracture"]) is False  # 中文不匹配英文
        assert _check_diagnosis_keywords("AMI", ["ami"]) is True  # 英文匹配


# ============================================================
# 约束1测试：主诊断 → 必做检查
# ============================================================
class TestConstraintMainDiagnosisRequiredExams:
    """测试 constraint_main_diagnosis_required_exams 约束"""

    def test_fracture_with_xray_no_violation(self):
        """骨折有X线检查 - 无违规"""
        record = AdmissionRecord(
            patient_id="T001", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="X线：左胫骨骨折",
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="切开复位内固定", anesthesia_type="全麻",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 0

    def test_fracture_without_xray_warning(self):
        """骨折无X线检查 - 警告"""
        record = AdmissionRecord(
            patient_id="T002", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",  # 无辅助检查
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 1
        assert violations[0][0] == "主诊断-必做检查-骨折"
        assert violations[0][2] == "warning"

    def test_pneumonia_without_chest_xray_warning(self):
        """肺炎无胸片/血常规 - 警告"""
        record = AdmissionRecord(
            patient_id="T003", age=30, gender="男",
            chief_complaint="发热咳嗽", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",  # 无辅助检查
            main_diagnosis="肺炎", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="陈晓华", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 1
        assert violations[0][0] == "主诊断-必做检查-肺炎"

    def test_pneumonia_with_chest_xray_no_violation(self):
        """肺炎有胸片和血常规 - 无违规"""
        record = AdmissionRecord(
            patient_id="T004", age=30, gender="男",
            chief_complaint="发热咳嗽", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="胸片：右下肺斑片影；血常规：WBC 12",
            main_diagnosis="肺炎", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="陈晓华", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 0

    def test_ami_without_ecg_critical(self):
        """心梗无心电图/心肌酶 - 严重"""
        record = AdmissionRecord(
            patient_id="T005", age=55, gender="男",
            chief_complaint="胸痛", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",  # 无辅助检查
            main_diagnosis="急性心肌梗死", secondary_diagnosis="",
            surgery_plan="PCI术", anesthesia_type="",
            doctor_name="周海涛", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 1
        assert violations[0][0] == "主诊断-必做检查-心梗"
        assert violations[0][2] == "critical"  # 心梗是严重级别

    def test_ami_with_ecg_no_violation(self):
        """心梗有心电图和心肌酶 - 无违规"""
        record = AdmissionRecord(
            patient_id="T006", age=55, gender="男",
            chief_complaint="胸痛", present_illness="...", past_history="",
            physical_exam="...",
            auxiliary_exam="心电图：V1-V4 ST段抬高；心肌酶：CK-MB升高",
            main_diagnosis="急性心肌梗死", secondary_diagnosis="",
            surgery_plan="PCI术", anesthesia_type="",
            doctor_name="周海涛", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_required_exams(record)
        assert len(violations) == 0


# ============================================================
# 约束2测试：性别 → 妇科诊断互斥
# ============================================================
class TestConstraintGenderGynecologyExclusive:
    """测试 constraint_gender_gynecology_exclusive 约束"""

    def test_male_with_pregnancy_critical(self):
        """男性有妊娠诊断 - 严重"""
        record = AdmissionRecord(
            patient_id="T007", age=30, gender="男",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="早孕", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="张三", admission_time="2026-01-01"
        )
        violations = constraint_gender_gynecology_exclusive(record)
        assert len(violations) == 1
        assert "男性妊娠" in violations[0][0]
        assert violations[0][2] == "critical"

    def test_male_no_violation(self):
        """男性无妇科诊断 - 无违规"""
        record = AdmissionRecord(
            patient_id="T008", age=30, gender="男",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="肺炎", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="李四", admission_time="2026-01-01"
        )
        violations = constraint_gender_gynecology_exclusive(record)
        assert len(violations) == 0

    def test_female_with_prostate_critical(self):
        """女性有前列腺诊断 - 严重"""
        record = AdmissionRecord(
            patient_id="T009", age=50, gender="女",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="前列腺增生", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="王五", admission_time="2026-01-01"
        )
        violations = constraint_gender_gynecology_exclusive(record)
        assert len(violations) == 1
        assert "女性前列腺" in violations[0][0]
        assert violations[0][2] == "critical"

    def test_female_no_violation(self):
        """女性无前列腺诊断 - 无违规"""
        record = AdmissionRecord(
            patient_id="T010", age=50, gender="女",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="子宫肌瘤", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="赵六", admission_time="2026-01-01"
        )
        violations = constraint_gender_gynecology_exclusive(record)
        assert len(violations) == 0


# ============================================================
# 约束3测试：年龄 → 疾病谱约束
# ============================================================
class TestConstraintAgeDiseaseProfile:
    """测试 constraint_age_disease_profile 约束"""

    def test_child_with_ami_critical(self):
        """儿童(<14)有心梗主诊 - 严重"""
        record = AdmissionRecord(
            patient_id="T011", age=10, gender="男",
            chief_complaint="胸痛", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="急性心肌梗死", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="儿科医生", admission_time="2026-01-01"
        )
        violations = constraint_age_disease_profile(record)
        assert len(violations) == 1
        assert "儿童心梗" in violations[0][0]
        assert violations[0][2] == "critical"

    def test_child_no_ami_no_violation(self):
        """儿童无心梗 - 无违规"""
        record = AdmissionRecord(
            patient_id="T012", age=10, gender="男",
            chief_complaint="发热", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="肺炎", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="儿科医生", admission_time="2026-01-01"
        )
        violations = constraint_age_disease_profile(record)
        assert len(violations) == 0

    def test_elderly_with_congenital_disease_warning(self):
        """老人(>65)有先天性疾病 - 警告"""
        record = AdmissionRecord(
            patient_id="T013", age=70, gender="女",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="先天性心脏病", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="心内科医生", admission_time="2026-01-01"
        )
        violations = constraint_age_disease_profile(record)
        assert len(violations) == 1
        assert "老年先天性疾病" in violations[0][0]
        assert violations[0][2] == "warning"

    def test_adult_congenital_no_violation(self):
        """成年人有先天性疾病 - 无违规（成年人可能有先心病）"""
        record = AdmissionRecord(
            patient_id="T014", age=30, gender="女",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="先天性心脏病", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="心内科医生", admission_time="2026-01-01"
        )
        violations = constraint_age_disease_profile(record)
        assert len(violations) == 0


# ============================================================
# 约束4测试：主诊断 → 手术操作匹配
# ============================================================
class TestConstraintMainDiagnosisSurgeryMatch:
    """测试 constraint_main_diagnosis_surgery_match 约束"""

    def test_fracture_with_ortho_surgery_no_violation(self):
        """骨折有骨科手术 - 无违规"""
        record = AdmissionRecord(
            patient_id="T015", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="X线：骨折",
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全麻",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_surgery_match(record)
        assert len(violations) == 0

    def test_fracture_without_surgery_warning(self):
        """骨折无骨科手术 - 警告"""
        record = AdmissionRecord(
            patient_id="T016", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="X线：骨折",
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="内科保守治疗", anesthesia_type="",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_surgery_match(record)
        assert len(violations) == 1
        assert "骨折" in violations[0][0]

    def test_eye_disease_with_eye_surgery_no_violation(self):
        """眼科疾病有眼科手术 - 无违规"""
        record = AdmissionRecord(
            patient_id="T017", age=70, gender="女",
            chief_complaint="视力下降", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="老年性白内障", secondary_diagnosis="",
            surgery_plan="白内障超声乳化联合人工晶体植入术", anesthesia_type="表面麻醉",
            doctor_name="眼科医生", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_surgery_match(record)
        assert len(violations) == 0

    def test_eye_disease_with_conservative_no_violation(self):
        """眼科疾病保守治疗 - 无违规（保守治疗不算违规）"""
        record = AdmissionRecord(
            patient_id="T018", age=70, gender="女",
            chief_complaint="视力下降", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="老年性白内障", secondary_diagnosis="",
            surgery_plan="保守治疗，门诊随访", anesthesia_type="",
            doctor_name="眼科医生", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_surgery_match(record)
        assert len(violations) == 0


# ============================================================
# 约束5测试：主诊断 → 既往史一致性
# ============================================================
class TestConstraintMainDiagnosisPastHistory:
    """测试 constraint_main_diagnosis_past_history 约束"""

    def test_diabetes_with_past_history_no_violation(self):
        """糖尿病有既往史 - 无违规"""
        record = AdmissionRecord(
            patient_id="T019", age=55, gender="男",
            chief_complaint="口干多饮", present_illness="...", past_history="2型糖尿病病史3年",
            physical_exam="...", auxiliary_exam="血糖升高",
            main_diagnosis="2型糖尿病", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="李娜", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_past_history(record)
        assert len(violations) == 0

    def test_diabetes_without_past_history_info(self):
        """糖尿病无既往史 - 提示"""
        record = AdmissionRecord(
            patient_id="T020", age=55, gender="男",
            chief_complaint="口干多饮", present_illness="...", past_history="",  # 无既往史
            physical_exam="...", auxiliary_exam="血糖升高",
            main_diagnosis="2型糖尿病", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="李娜", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_past_history(record)
        assert len(violations) == 1
        assert "糖尿病" in violations[0][0]
        assert violations[0][2] == "info"  # 是info级别

    def test_hypertension_without_past_history_info(self):
        """高血压无既往史 - 提示"""
        record = AdmissionRecord(
            patient_id="T021", age=60, gender="男",
            chief_complaint="头晕", present_illness="...", past_history="",  # 无既往史
            physical_exam="...", auxiliary_exam="血压偏高",
            main_diagnosis="高血压", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",
            doctor_name="周海涛", admission_time="2026-01-01"
        )
        violations = constraint_main_diagnosis_past_history(record)
        assert len(violations) == 1
        assert "高血压" in violations[0][0]


# ============================================================
# 约束6测试：手术操作 → 麻醉方式约束
# ============================================================
class TestConstraintSurgeryAnesthesiaMatch:
    """测试 constraint_surgery_anesthesia_match 约束"""

    def test_major_surgery_with_anesthesia_no_violation(self):
        """重大手术有麻醉方式 - 无违规"""
        record = AdmissionRecord(
            patient_id="T022", age=55, gender="男",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="胆囊结石", secondary_diagnosis="",
            surgery_plan="腹腔镜下胆囊切除术", anesthesia_type="全身麻醉",
            doctor_name="肝胆外科医生", admission_time="2026-01-01"
        )
        violations = constraint_surgery_anesthesia_match(record)
        assert len(violations) == 0

    def test_major_surgery_without_anesthesia_warning(self):
        """重大手术无麻醉方式 - 警告"""
        record = AdmissionRecord(
            patient_id="T023", age=55, gender="男",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="胆囊结石", secondary_diagnosis="",
            surgery_plan="腹腔镜下胆囊切除术", anesthesia_type="",  # 无麻醉方式
            doctor_name="肝胆外科医生", admission_time="2026-01-01"
        )
        violations = constraint_surgery_anesthesia_match(record)
        assert len(violations) == 1
        assert "全麻要求" in violations[0][0]

    def test_minor_surgery_no_anesthesia_no_violation(self):
        """小手术无麻醉 - 无违规（非重大手术）"""
        record = AdmissionRecord(
            patient_id="T024", age=30, gender="女",
            chief_complaint="...", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",
            main_diagnosis="脂肪瘤", secondary_diagnosis="",
            surgery_plan="脂肪瘤切除术", anesthesia_type="",  # 小手术可以不写麻醉
            doctor_name="普外科医生", admission_time="2026-01-01"
        )
        violations = constraint_surgery_anesthesia_match(record)
        assert len(violations) == 0


# ============================================================
# 整体约束测试
# ============================================================
class TestGetAllConstraints:
    """测试 get_all_constraints 函数"""

    def test_returns_six_constraints(self):
        """返回6个约束"""
        constraints = get_all_constraints()
        assert len(constraints) == 6

    def test_constraint_structure(self):
        """每个约束结构正确"""
        constraints = get_all_constraints()
        for name, func, desc in constraints:
            assert isinstance(name, str)
            assert callable(func)
            assert isinstance(desc, str)


class TestValidateSingleRecord:
    """测试 validate_single_record 函数"""

    def test_normal_record_no_violations(self):
        """正常记录无违规"""
        record = AdmissionRecord(
            patient_id="T025", age=45, gender="男",
            chief_complaint="外伤", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="X线：骨折",
            main_diagnosis="左胫骨骨折", secondary_diagnosis="",
            surgery_plan="左胫骨骨折切开复位内固定术", anesthesia_type="全身麻醉",
            doctor_name="刘洋", admission_time="2026-01-01"
        )
        violations = validate_single_record(record)
        # 正常骨折有X线、有手术、有麻醉，应该无违规
        assert len(violations) == 0

    def test_multiple_violations(self):
        """单条记录可能有多条违规"""
        record = AdmissionRecord(
            patient_id="T026", age=10, gender="男",
            chief_complaint="胸痛", present_illness="...", past_history="",
            physical_exam="...", auxiliary_exam="",  # 无辅助检查
            main_diagnosis="急性心肌梗死", secondary_diagnosis="",
            surgery_plan="", anesthesia_type="",  # 无手术、无麻醉
            doctor_name="儿科医生", admission_time="2026-01-01"
        )
        violations = validate_single_record(record)
        # 儿童心梗: 约束3 违反
        # 心梗无检查: 约束1 违反
        # 无手术无麻醉: 约束4和约束6可能违反
        assert len(violations) >= 2  # 至少有2条违规


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
