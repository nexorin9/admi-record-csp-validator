"""
CSP约束定义模块
定义入院记录字段间的逻辑约束
"""
from typing import List, Tuple, Callable, Any
from src.models import AdmissionRecord


# 约束违反描述模板
ConstraintResult = Tuple[str, str, str, str]  # (约束名, 违反描述, 严重程度, 整改建议)


def _check_diagnosis_keywords(text: str, keywords: List[str]) -> bool:
    """检查文本中是否包含任意一个关键词"""
    if not text:
        return False
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in keywords)


# ============================================================
# 约束1：主诊断 → 必做检查
# ============================================================
def constraint_main_diagnosis_required_exams(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    主诊断 → 必做检查约束
    骨折 → X线/CT
    肺炎 → 胸片/血常规
    心梗 → 心肌酶/心电图
    """
    violations = []
    main_diag = record.main_diagnosis
    aux_exam = record.auxiliary_exam

    # 骨折 → X线/CT
    if _check_diagnosis_keywords(main_diag, ['骨折', '骨裂', '粉碎性骨折']):
        if not _check_diagnosis_keywords(aux_exam, ['X线', 'CT', 'X-ray', 'CR', 'DR']):
            violations.append((
                '主诊断-必做检查-骨折',
                f'主诊断为骨折，但未开X线/CT检查',
                'warning',
                f'建议为骨折患者开具X线或CT检查以明确骨折部位及程度'
            ))

    # 肺炎 → 胸片/血常规
    if _check_diagnosis_keywords(main_diag, ['肺炎', '支气管肺炎', '大叶性肺炎']):
        if not _check_diagnosis_keywords(aux_exam, ['胸片', 'X线', '血常规', 'CRP']):
            violations.append((
                '主诊断-必做检查-肺炎',
                f'主诊断为肺炎，但未开胸片或血常规检查',
                'warning',
                f'建议为肺炎患者开具胸片和血常规检查以评估感染程度'
            ))

    # 心梗 → 心肌酶/心电图
    if _check_diagnosis_keywords(main_diag, ['心梗', '心肌梗死', 'AMI']):
        if not _check_diagnosis_keywords(aux_exam, ['心肌酶', '心电图', 'ECG', '肌钙蛋白', 'CK-MB']):
            violations.append((
                '主诊断-必做检查-心梗',
                f'主诊断为心梗，但未开心肌酶或心电图检查',
                'critical',
                f'心梗患者必须立即完善心肌酶谱及心电图检查，请立即补开'
            ))

    return violations


# ============================================================
# 约束2：性别 → 妇科诊断互斥
# ============================================================
def constraint_gender_gynecology_exclusive(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    性别 → 妇科诊断互斥约束
    男性不能有妊娠相关诊断
    女性不能有前列腺诊断
    """
    violations = []
    gender = record.gender
    main_diag = record.main_diagnosis
    secondary_diag = record.secondary_diagnosis
    all_diagnoses = f'{main_diag} {secondary_diag}'

    # 男性不能有妊娠相关诊断
    if gender == '男':
        pregnancy_keywords = ['妊娠', '怀孕', '宫内孕', '早孕', '中孕', '晚孕', '人流', '药流', '人流术']
        if _check_diagnosis_keywords(all_diagnoses, pregnancy_keywords):
            violations.append((
                '性别-诊断互斥-男性妊娠',
                f'患者性别为男性，但诊断中包含妊娠相关描述',
                'critical',
                f'男性患者不可能存在妊娠情况，请核实诊断是否正确或性别是否填错'
            ))

    # 女性不能有前列腺诊断
    if gender == '女':
        prostate_keywords = ['前列腺', '前列腺癌', '前列腺炎', '前列腺增生']
        if _check_diagnosis_keywords(all_diagnoses, prostate_keywords):
            violations.append((
                '性别-诊断互斥-女性前列腺',
                f'患者性别为女性，但诊断中包含前列腺相关描述',
                'critical',
                f'女性患者不可能存在前列腺疾病，请核实诊断是否正确或性别是否填错'
            ))

    return violations


# ============================================================
# 约束3：年龄 → 疾病谱约束
# ============================================================
def constraint_age_disease_profile(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    年龄 → 疾病谱约束
    儿童(age<14)不能有心梗主诊
    老人(age>65)不能有先天性疾病主诊
    """
    violations = []
    age = record.age
    main_diag = record.main_diagnosis

    # 儿童不能有心梗主诊
    if age < 14:
        if _check_diagnosis_keywords(main_diag, ['心梗', '心肌梗死', 'AMI']):
            violations.append((
                '年龄-疾病谱-儿童心梗',
                f'患者年龄为{age}岁（儿童），但主诊断为心肌梗死',
                'critical',
                f'儿童心肌梗死极为罕见，请核实诊断是否准确，或是否为先天性心脏病继发'
            ))

    # 老人不能有先天性疾病主诊
    if age > 65:
        congenital_keywords = ['先天性', '先天畸形', '先天性心脏病', '房间隔缺损', '室间隔缺损']
        if _check_diagnosis_keywords(main_diag, congenital_keywords):
            violations.append((
                '年龄-疾病谱-老年先天性疾病',
                f'患者年龄为{age}岁（>65岁），但主诊断为先天性疾病',
                'warning',
                f'65岁以上患者主诊为先天性疾病不合常理，可能是既往病史误填为主诊，建议核实'
            ))

    return violations


# ============================================================
# 约束4：主诊断 → 手术操作匹配
# ============================================================
def constraint_main_diagnosis_surgery_match(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    主诊断 → 手术操作匹配约束
    骨折主诊 → 骨科/外科手术
    眼科主诊 → 眼科手术
    """
    violations = []
    main_diag = record.main_diagnosis
    surgery_plan = record.surgery_plan

    # 骨折主诊 → 骨科/外科手术
    if _check_diagnosis_keywords(main_diag, ['骨折', '骨裂']):
        ortho_keywords = ['骨折内固定', '钢板', '螺钉', '髓内钉', '外固定', '石膏', '牵引', '骨科']
        general_surgery_keywords = ['切开复位', '清创', '缝合']
        if not (_check_diagnosis_keywords(surgery_plan, ortho_keywords) or
                _check_diagnosis_keywords(surgery_plan, general_surgery_keywords)):
            violations.append((
                '主诊断-手术匹配-骨折',
                f'主诊断为骨折，但手术计划中无骨科/外科相关手术安排',
                'warning',
                f'骨折患者通常需要骨科手术处理（如切开复位内固定），请补充手术计划'
            ))

    # 眼科主诊 → 眼科手术
    if _check_diagnosis_keywords(main_diag, ['白内障', '青光眼', '视网膜', '角膜', '虹膜']):
        eye_surgery_keywords = ['白内障超声乳化', '晶体植入', '玻璃体切割', '抗青光眼手术', '眼科']
        if not _check_diagnosis_keywords(surgery_plan, eye_surgery_keywords):
            # 排除内科保守治疗的情况
            if _check_diagnosis_keywords(surgery_plan, ['保守', '药物', '观察']):
                pass  # 保守治疗不算违规
            else:
                violations.append((
                    '主诊断-手术匹配-眼科',
                    f'主诊断为眼科疾病，但手术计划中无眼科手术安排',
                    'warning',
                    f'眼科疾病患者如需手术治疗，应安排相应眼科手术，请补充或注明保守治疗'
                ))

    return violations


# ============================================================
# 约束5：主诊断 → 既往史一致性
# ============================================================
def constraint_main_diagnosis_past_history(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    主诊断 → 既往史一致性约束
    糖尿病主诊 → 既往史应有糖尿病相关记录
    高血压主诊 → 既往史应有高血压相关记录
    """
    violations = []
    main_diag = record.main_diagnosis
    past_history = record.past_history

    # 糖尿病主诊 → 既往史应有糖尿病记录
    if _check_diagnosis_keywords(main_diag, ['糖尿病', 'DM', '2型糖尿病', '1型糖尿病']):
        if not _check_diagnosis_keywords(past_history, ['糖尿病', 'DM', '高血糖']):
            violations.append((
                '主诊断-既往史-糖尿病',
                f'主诊断为糖尿病，但既往史中无糖尿病相关记录',
                'info',
                f'糖尿病通常为慢性病史，建议在既往史中补充糖尿病病程及用药情况'
            ))

    # 高血压主诊 → 既往史应有高血压记录
    if _check_diagnosis_keywords(main_diag, ['高血压', '高血压病', '原发性高血压']):
        if not _check_diagnosis_keywords(past_history, ['高血压', '血压高']):
            violations.append((
                '主诊断-既往史-高血压',
                f'主诊断为高血压，但既往史中无高血压相关记录',
                'info',
                f'高血压通常为慢性病史，建议在既往史中补充高血压病程及用药情况'
            ))

    return violations


# ============================================================
# 约束6：手术操作 → 麻醉方式约束
# ============================================================
def constraint_surgery_anesthesia_match(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    手术操作 → 麻醉方式约束
    全身麻醉手术 → 应有麻醉记录
    """
    violations = []
    surgery_plan = record.surgery_plan
    anesthesia_type = record.anesthesia_type

    # 骨科手术、腹部手术、胸科手术、心外科手术通常需要全麻
    major_surgery_keywords = ['骨折内固定', '剖腹', '腹部', '胸科', '心脏', '开颅', '腹腔镜', '宫腔镜',
                               '关节置换', '膝关节', '髋关节', '结肠', '直肠', '胃癌', '肠癌', '癌根治']
    is_major_surgery = _check_diagnosis_keywords(surgery_plan, major_surgery_keywords)

    if is_major_surgery:
        # 全麻相关关键词
        ga_keywords = ['全麻', '全身麻醉', '静脉复合', '插管']
        has_ga = _check_diagnosis_keywords(anesthesia_type, ga_keywords)

        if not has_ga:
            # 不是全麻，看是否至少写了局麻/椎管内
            regional_keywords = ['硬膜外', '腰麻', '蛛网膜下腔', '臂丛', '神经阻滞']
            has_regional = _check_diagnosis_keywords(anesthesia_type, regional_keywords)

            if not has_regional:
                violations.append((
                    '手术-麻醉方式-全麻要求',
                    f'拟行重大手术（{surgery_plan[:20]}...），但麻醉方式未注明全麻或椎管内麻醉',
                    'warning',
                    f'重大手术通常需要全身麻醉或椎管内麻醉，请补充麻醉方式记录'
                ))

    return violations


# ============================================================
# 约束注册表
# ============================================================
def get_all_constraints() -> List[Tuple[str, Callable, str]]:
    """
    返回所有约束的列表
    每个元素为 (约束名称, 约束函数, 约束描述)
    """
    constraints = [
        ('主诊断-必做检查', constraint_main_diagnosis_required_exams,
         '主诊断对应必做检查项目：骨折→X线/CT，肺炎→胸片/血常规，心梗→心肌酶/心电图'),
        ('性别-诊断互斥', constraint_gender_gynecology_exclusive,
         '性别与妇科/男科诊断互斥：男性不能有妊娠诊断，女性不能有前列腺诊断'),
        ('年龄-疾病谱', constraint_age_disease_profile,
         '年龄与疾病谱匹配：儿童不能心梗，老人不能先天性疾病'),
        ('主诊断-手术匹配', constraint_main_diagnosis_surgery_match,
         '主诊断与手术操作匹配：骨折→骨科手术，眼科疾病→眼科手术'),
        ('主诊断-既往史', constraint_main_diagnosis_past_history,
         '主诊断与既往史一致性：糖尿病/高血压主诊应有相应既往史'),
        ('手术-麻醉方式', constraint_surgery_anesthesia_match,
         '重大手术应有相应麻醉方式记录'),
    ]
    return constraints


def validate_single_record(record: AdmissionRecord) -> List[ConstraintResult]:
    """
    对单条入院记录执行所有约束检查
    返回所有违反约束的结果列表
    """
    all_violations = []

    for name, func, desc in get_all_constraints():
        try:
            violations = func(record)
            all_violations.extend(violations)
        except Exception:
            # 约束函数执行出错时跳过，不阻塞其他约束
            pass

    return all_violations
