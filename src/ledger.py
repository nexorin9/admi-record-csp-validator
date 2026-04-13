"""
Ledger输出模块
生成CLI文本格式、JSON格式和HTML格式的验证结果报告
"""
import json
import logging
from typing import List, Dict, Any, Tuple
from collections import defaultdict
from src.models import AdmissionRecord, ConstraintViolation

logger = logging.getLogger(__name__)


def format_ledger_cli(violations: List[ConstraintViolation]) -> str:
    """
    生成CLI友好格式的Ledger输出

    Args:
        violations: 约束违反列表

    Returns:
        str: CLI格式的文本输出
    """
    lines = []
    lines.append("=" * 70)
    lines.append("入院记录CSP逻辑验证 - Ledger报告")
    lines.append("=" * 70)

    # 摘要统计
    summary = aggregate_by_constraint(violations)
    total_records = len(set(v.record.patient_id for v in violations)) if violations else 0
    total_violations = len(violations)

    lines.append(f"\n【摘要统计】")
    lines.append(f"  违反约束记录数: {total_records}")
    lines.append(f"  约束违反总数: {total_violations}")

    # 按约束类型统计
    lines.append(f"\n【按约束类型分布】")
    if summary['by_constraint']:
        for constraint_name, count in sorted(summary['by_constraint'].items(), key=lambda x: -x[1]):
            severity_marker = _get_severity_marker(summary['by_severity'].get(constraint_name, 'warning'))
            lines.append(f"  {severity_marker} {constraint_name}: {count}条")
    else:
        lines.append("  （无违反记录）")

    # 按严重程度统计
    lines.append(f"\n【按严重程度分布】")
    if summary['by_severity']:
        for severity, count in sorted(summary['by_severity'].items(), key=lambda x: -x[1]):
            marker = _severity_to_marker(severity)
            lines.append(f"  {marker} {severity}: {count}条")
    else:
        lines.append("  （无违反记录）")

    # 按严重程度分组的详细记录
    by_severity = aggregate_by_severity(violations)
    if by_severity:
        lines.append(f"\n{'=' * 70}")
        lines.append("【违反明细（按严重程度分组）】")
        lines.append("=" * 70)

        severity_order = ['critical', 'warning', 'info']
        severity_names = {'critical': '严重', 'warning': '警告', 'info': '提示'}

        for severity in severity_order:
            if severity not in by_severity or not by_severity[severity]:
                continue

            marker = _severity_to_marker(severity)
            severity_label = severity_names.get(severity, severity)
            severity_info = get_severity_info(severity)
            patients_in_group = by_severity[severity]

            lines.append(f"\n{'─' * 60}")
            lines.append(f"◆ {marker} 【{severity_label}】级别 — 共 {len(patients_in_group)} 名患者, {sum(len(vs) for vs in patients_in_group.values())} 项违规")
            lines.append(f"   说明: {severity_info['description']}")
            lines.append(f"{'─' * 60}")

            for patient_id, patient_violations in patients_in_group.items():
                lines.append(f"\n  ▶ 患者ID: {patient_id}")
                lines.append(f"    主诊断: {patient_violations[0].record.main_diagnosis}")
                lines.append(f"    违反数: {len(patient_violations)}条")

                for i, v in enumerate(patient_violations, 1):
                    v_marker = _severity_to_marker(v.severity)
                    v_severity_label = get_severity_info(v.severity)['label']
                    detailed_desc = format_violation_description(v, i, len(violations))
                    correction = generate_correction_suggestion(v)
                    detail_parts = _build_violation_detail_parts(v)

                    lines.append(f"    [{i}] {v_marker} {v.constraint_name} 【{v_severity_label}】")
                    lines.append(f"        详细描述: {detailed_desc}")
                    lines.append(f"        违规类型: {detail_parts['violation_type']}")
                    lines.append(f"        期望行为: {detail_parts['expected']}")
                    lines.append(f"        整改建议: {correction}")

    lines.append("\n" + "=" * 70)
    lines.append("报告生成完毕")
    lines.append("=" * 70)

    return "\n".join(lines)


def format_ledger_json(violations: List[ConstraintViolation], include_details: bool = True) -> str:
    """
    生成JSON格式的Ledger输出

    Args:
        violations: 约束违反列表
        include_details: 是否包含详细违规信息（默认True）

    Returns:
        str: JSON格式字符串
    """
    summary = aggregate_by_constraint(violations)

    # 构建JSON结构
    result = {
        "report_type": "入院记录CSP逻辑验证Ledger",
        "summary": {
            "total_violations": len(violations),
            "records_with_violations": len(set(v.record.patient_id for v in violations)) if violations else 0,
            "by_constraint": summary['by_constraint'],
            "by_severity": summary['by_severity']
        },
        "violations": []
    }

    # 添加详细违规信息
    for i, v in enumerate(violations, 1):
        severity_info = get_severity_info(v.severity)
        detail_parts = _build_violation_detail_parts(v)
        correction = generate_correction_suggestion(v)

        if include_details:
            result["violations"].append({
                "patient_id": v.record.patient_id,
                "record_index": i,
                "patient_age": v.record.age,
                "patient_gender": v.record.gender,
                "main_diagnosis": v.record.main_diagnosis,
                "constraint_name": v.constraint_name,
                "violation_type": detail_parts['violation_type'],
                "severity": v.severity,
                "severity_label": severity_info['label'],
                "description": format_violation_description(v, i, len(violations)),
                "expected": detail_parts['expected'],
                "actual": detail_parts['actual'],
                "clinical_note": detail_parts['clinical_note'],
                "suggestion": correction
            })
        else:
            result["violations"].append({
                "patient_id": v.record.patient_id,
                "patient_age": v.record.age,
                "patient_gender": v.record.gender,
                "main_diagnosis": v.record.main_diagnosis,
                "constraint_name": v.constraint_name,
                "constraint_description": v.constraint_description,
                "severity": v.severity,
                "actual_value": v.actual_value,
                "suggestion": v.suggestion
            })

    return json.dumps(result, ensure_ascii=False, indent=2)


def aggregate_by_constraint(violations: List[ConstraintViolation]) -> Dict[str, Any]:
    """
    按约束类型聚合违规统计

    Args:
        violations: 约束违反列表

    Returns:
        Dict containing:
            - by_constraint: Dict[str, int], 按约束名称统计
            - by_severity: Dict[str, int], 按严重程度统计
            - total: int, 总违规数
    """
    by_constraint: Dict[str, int] = defaultdict(int)
    by_severity: Dict[str, int] = defaultdict(int)
    severity_map: Dict[str, str] = {}

    for v in violations:
        by_constraint[v.constraint_name] += 1
        by_severity[v.severity] += 1
        severity_map[v.constraint_name] = v.severity

    return {
        'by_constraint': dict(by_constraint),
        'by_severity': dict(by_severity),
        'severity_map': severity_map,
        'total': len(violations)
    }


def aggregate_by_severity(violations: List[ConstraintViolation]) -> Dict[str, Dict[str, List[ConstraintViolation]]]:
    """
    按严重程度聚合违规记录，先分组再按患者聚合

    Args:
        violations: 约束违反列表

    Returns:
        Dict[str, Dict[str, List[ConstraintViolation]]]: 按严重程度分组，每组内按patient_id分组的违规记录
        严重程度顺序：critical > warning > info
    """
    by_severity: Dict[str, List[ConstraintViolation]] = {
        'critical': [],
        'warning': [],
        'info': []
    }

    for v in violations:
        if v.severity in by_severity:
            by_severity[v.severity].append(v)

    # 按严重程度排序（critical > warning > info）
    sorted_severity_order = ['critical', 'warning', 'info']
    result = {}
    for sev in sorted_severity_order:
        if by_severity[sev]:
            # 每组内按患者聚合
            by_record: Dict[str, List[ConstraintViolation]] = defaultdict(list)
            for v in by_severity[sev]:
                by_record[v.record.patient_id].append(v)
            # 按违规数量降序排序
            result[sev] = {
                k: v for k, v in sorted(
                    by_record.items(),
                    key=lambda x: -len(x[1])
                )
            }

    return result


def aggregate_by_record(violations: List[ConstraintViolation]) -> Dict[str, List[ConstraintViolation]]:
    """
    按患者聚合违规记录

    Args:
        violations: 约束违反列表

    Returns:
        Dict[str, List[ConstraintViolation]]: 按patient_id分组的违规记录
    """
    by_record: Dict[str, List[ConstraintViolation]] = defaultdict(list)

    for v in violations:
        by_record[v.record.patient_id].append(v)

    # 按违规数量降序排序
    sorted_aggregated = {
        k: v for k, v in sorted(
            by_record.items(),
            key=lambda x: -len(x[1])
        )
    }

    return sorted_aggregated


def generate_summary_stats(violations: List[ConstraintViolation], total_records: int) -> Dict[str, Any]:
    """
    生成验证摘要统计

    Args:
        violations: 约束违反列表
        total_records: 总记录数

    Returns:
        Dict containing summary statistics
    """
    records_with_violations = len(set(v.record.patient_id for v in violations)) if violations else 0
    clean_records = total_records - records_with_violations

    summary_by_constraint = aggregate_by_constraint(violations)

    return {
        'total_records': total_records,
        'records_with_violations': records_with_violations,
        'clean_records': clean_records,
        'violation_rate': round(records_with_violations / total_records * 100, 2) if total_records > 0 else 0,
        'total_violations': len(violations),
        'violations_by_constraint': summary_by_constraint['by_constraint'],
        'violations_by_severity': summary_by_constraint['by_severity']
    }


def _get_severity_marker(constraint_name: str) -> str:
    """获取约束对应的严重程度标记"""
    severity_map = {
        '主诊断-必做检查': 'warning',
        '性别-诊断互斥': 'critical',
        '年龄-疾病谱': 'critical',
        '主诊断-手术匹配': 'warning',
        '主诊断-既往史': 'info',
        '手术-麻醉方式': 'warning',
    }
    return _severity_to_marker(severity_map.get(constraint_name, 'warning'))


def _severity_to_marker(severity: str) -> str:
    """严重程度转标记符号"""
    markers = {
        'critical': '🔴',
        'warning': '🟡',
        'info': '🔵'
    }
    return markers.get(severity, '⚪')


def format_violation_description(
    violation: ConstraintViolation,
    record_index: int,
    total_records: int = 0
) -> str:
    """
    为每个约束违反生成详细的人类可读描述

    Args:
        violation: ConstraintViolation 实例
        record_index: 记录索引（从1开始）
        total_records: 总记录数（可选，用于显示"第N条记录"）

    Returns:
        str: 格式化的违规描述，格式：'患者XXX（第N条记录）主诊断为[XXX]，但[约束说明]；实际值为[YYY]'
    """
    patient_id = violation.record.patient_id
    main_diagnosis = violation.record.main_diagnosis
    constraint_desc = violation.constraint_description
    actual_value = violation.actual_value
    severity = violation.severity

    # 构建索引描述
    if total_records > 0:
        index_desc = f"第{record_index}条记录（共{total_records}条）"
    else:
        index_desc = f"第{record_index}条记录"

    # 根据约束类型构建详细描述
    detail_parts = _build_violation_detail_parts(violation)

    # 组装完整描述
    description = (
        f"患者{patient_id}（{index_desc}）主诊断为「{main_diagnosis}」，"
        f"但{constraint_desc}；实际值为：{actual_value}"
    )

    return description


def _build_violation_detail_parts(violation: ConstraintViolation) -> Dict[str, str]:
    """
    根据约束类型构建违规详细描述的各个部分

    Returns:
        Dict containing:
            - violation_type: 违规类型（检查缺失/诊断错误/逻辑矛盾等）
            - expected: 期望值/行为
            - actual: 实际值/行为
            - clinical_note: 临床说明（可选）
    """
    parts = {
        'violation_type': '',
        'expected': '',
        'actual': '',
        'clinical_note': ''
    }
    constraint_name = violation.constraint_name
    record = violation.record

    if '主诊断-必做检查' in constraint_name:
        parts['violation_type'] = '检查项目缺失'
        if '骨折' in constraint_name:
            parts['expected'] = '骨折患者应完善X线或CT检查以明确骨折部位及程度'
            parts['actual'] = f"辅助检查仅记载：{record.auxiliary_exam if record.auxiliary_exam else '（未填写）'}"
            parts['clinical_note'] = 'X线/CT对骨折分型、手术方案制定至关重要'
        elif '肺炎' in constraint_name:
            parts['expected'] = '肺炎患者应完善胸片和血常规检查以评估感染程度'
            parts['actual'] = f"辅助检查仅记载：{record.auxiliary_exam if record.auxiliary_exam else '（未填写）'}"
            parts['clinical_note'] = '胸片可明确炎症范围，血常规可评估感染类型'
        elif '心梗' in constraint_name:
            parts['expected'] = '心梗患者必须立即完善心肌酶谱及心电图检查'
            parts['actual'] = f"辅助检查仅记载：{record.auxiliary_exam if record.auxiliary_exam else '（未填写）'}"
            parts['clinical_note'] = '心肌酶和心电图是急性心梗诊断的必要依据'

    elif '性别-诊断互斥' in constraint_name:
        parts['violation_type'] = '诊断与性别矛盾'
        if '男性妊娠' in constraint_name:
            parts['expected'] = '男性患者不可能存在妊娠情况'
            parts['actual'] = f"性别：{record.gender}，但诊断包含妊娠相关描述"
            parts['clinical_note'] = '请核实诊断是否正确或性别是否填写错误'
        elif '女性前列腺' in constraint_name:
            parts['expected'] = '女性患者不可能存在前列腺疾病'
            parts['actual'] = f"性别：{record.gender}，但诊断包含前列腺相关描述"
            parts['clinical_note'] = '请核实诊断是否正确或性别是否填写错误'

    elif '年龄-疾病谱' in constraint_name:
        parts['violation_type'] = '诊断与年龄矛盾'
        if '儿童心梗' in constraint_name:
            parts['expected'] = '儿童心肌梗死极为罕见，多为先天性心脏病或川崎病继发'
            parts['actual'] = f"年龄：{record.age}岁，主诊断：{record.main_diagnosis}"
            parts['clinical_note'] = '建议复核诊断是否为先天性心脏病继发'
        elif '老年先天性疾病' in constraint_name:
            parts['expected'] = '65岁以上患者主诊先天性疾病不合常理'
            parts['actual'] = f"年龄：{record.age}岁，主诊断：{record.main_diagnosis}"
            parts['clinical_note'] = '可能是既往病史误填为主诊，建议核实'

    elif '主诊断-手术匹配' in constraint_name:
        parts['violation_type'] = '手术与诊断不匹配'
        if '骨折' in constraint_name:
            parts['expected'] = '骨折患者通常需要骨科手术处理（如切开复位内固定）'
            parts['actual'] = f"主诊断：{record.main_diagnosis}，手术计划：{record.surgery_plan if record.surgery_plan else '（未填写）'}"
            parts['clinical_note'] = '如采取保守治疗，请在病历中说明原因'
        elif '眼科' in constraint_name:
            parts['expected'] = '眼科疾病患者如需手术治疗，应安排相应眼科手术'
            parts['actual'] = f"主诊断：{record.main_diagnosis}，手术计划：{record.surgery_plan if record.surgery_plan else '（未填写）'}"
            parts['clinical_note'] = '如采取保守治疗，请在病历中注明'

    elif '主诊断-既往史' in constraint_name:
        parts['violation_type'] = '既往史缺失'
        if '糖尿病' in constraint_name:
            parts['expected'] = '糖尿病通常为慢性病史，应在既往史中补充糖尿病病程及用药情况'
            parts['actual'] = f"主诊断：{record.main_diagnosis}，既往史：{record.past_history if record.past_history else '（未填写）'}"
            parts['clinical_note'] = '有助于了解患者血糖控制情况及并发症风险'
        elif '高血压' in constraint_name:
            parts['expected'] = '高血压通常为慢性病史，应在既往史中补充高血压病程及用药情况'
            parts['actual'] = f"主诊断：{record.main_diagnosis}，既往史：{record.past_history if record.past_history else '（未填写）'}"
            parts['clinical_note'] = '有助于了解患者血压控制情况及心血管风险'

    elif '手术-麻醉方式' in constraint_name:
        parts['violation_type'] = '麻醉方式缺失'
        parts['expected'] = '重大手术通常需要全身麻醉或椎管内麻醉'
        parts['actual'] = f"手术计划：{record.surgery_plan}，麻醉方式：{record.anesthesia_type if record.anesthesia_type else '（未填写）'}"
        parts['clinical_note'] = '麻醉方式是手术安全的重要保障'

    else:
        parts['violation_type'] = '逻辑约束违反'
        parts['expected'] = violation.constraint_description
        parts['actual'] = violation.actual_value

    return parts


def get_severity_info(severity: str) -> Dict[str, str]:
    """
    获取严重程度的详细信息

    Args:
        severity: 严重程度级别 (critical/warning/info)

    Returns:
        Dict containing:
            - label: 严重程度标签（严重/警告/提示）
            - color: 颜色代码（用于HTML）
            - marker: 标记符号
            - description: 严重程度说明
    """
    severity_info = {
        'critical': {
            'label': '严重',
            'color': '#dc3545',
            'marker': '🔴',
            'description': '可能导致医疗安全事件或重大医疗质量问题的违规',
            'priority': 1
        },
        'warning': {
            'label': '警告',
            'color': '#ffc107',
            'marker': '🟡',
            'description': '需要关注和整改的违规，如不处理可能发展为严重问题',
            'priority': 2
        },
        'info': {
            'label': '提示',
            'color': '#17a2b8',
            'marker': '🔵',
            'description': '信息性提醒，建议优化但不影响医疗安全',
            'priority': 3
        }
    }
    return severity_info.get(severity, {
        'label': '未知',
        'color': '#6c757d',
        'marker': '⚪',
        'description': '严重程度未知',
        'priority': 4
    })


def generate_correction_suggestion(violation: ConstraintViolation) -> str:
    """
    为违规生成详细的整改建议

    Args:
        violation: ConstraintViolation 实例

    Returns:
        str: 格式化的整改建议
    """
    suggestion = violation.suggestion
    record = violation.record
    constraint_name = violation.constraint_name

    # 构建基于当前记录状态的详细建议
    detail_parts = _build_violation_detail_parts(violation)

    # 基础建议（来自约束定义）
    base_suggestion = suggestion

    # 添加记录特定的补充建议
    supplements = []

    if '主诊断-必做检查' in constraint_name:
        if not record.auxiliary_exam or record.auxiliary_exam.strip() == '':
            supplements.append('请立即补开相应检查医嘱')
        else:
            supplements.append('建议补充完善相应检查项目')

    elif '性别-诊断互斥' in constraint_name:
        supplements.append('请核实患者性别信息')
        supplements.append('如诊断错误请更正诊断')

    elif '年龄-疾病谱' in constraint_name:
        supplements.append('请复核诊断依据')
        supplements.append('如为先心病继发，请在诊断中注明')

    elif '主诊断-手术匹配' in constraint_name:
        if not record.surgery_plan or record.surgery_plan.strip() == '':
            supplements.append('请评估手术指征并制定手术计划')
        else:
            supplements.append('请在病程记录中说明手术方案选择理由')

    elif '主诊断-既往史' in constraint_name:
        supplements.append('请追问患者病史并补充既往史记录')

    elif '手术-麻醉方式' in constraint_name:
        if not record.anesthesia_type or record.anesthesia_type.strip() == '':
            supplements.append('请立即完善麻醉方式记录')
        else:
            supplements.append('请与麻醉科确认麻醉方案')

    # 组合建议
    all_suggestions = [base_suggestion] + supplements
    return '；'.join(all_suggestions)


def format_violation_with_details(
    violation: ConstraintViolation,
    record_index: int,
    total_records: int = 0
) -> Dict[str, str]:
    """
    格式化解约违反详情，包含所有详细信息

    Args:
        violation: ConstraintViolation 实例
        record_index: 记录索引（从1开始）
        total_records: 总记录数

    Returns:
        Dict containing all formatted violation details
    """
    severity_info = get_severity_info(violation.severity)
    detail_parts = _build_violation_detail_parts(violation)
    correction = generate_correction_suggestion(violation)

    return {
        'patient_id': violation.record.patient_id,
        'record_index': record_index,
        'main_diagnosis': violation.record.main_diagnosis,
        'constraint_name': violation.constraint_name,
        'violation_type': detail_parts['violation_type'],
        'severity': violation.severity,
        'severity_label': severity_info['label'],
        'severity_color': severity_info['color'],
        'severity_marker': severity_info['marker'],
        'description': format_violation_description(violation, record_index, total_records),
        'expected': detail_parts['expected'],
        'actual': detail_parts['actual'],
        'clinical_note': detail_parts['clinical_note'],
        'suggestion': correction,
        'patient_age': violation.record.age,
        'patient_gender': violation.record.gender,
    }


def format_violation_detail(v: ConstraintViolation, index: int) -> str:
    """
    格式化单条违规记录

    Args:
        v: ConstraintViolation 实例
        index: 序号

    Returns:
        str: 格式化后的违规描述
    """
    marker = _severity_to_marker(v.severity)
    lines = [
        f"[{index}] {marker} {v.constraint_name}",
        f"    患者: {v.record.patient_id} ({v.record.gender}, {v.record.age}岁)",
        f"    主诊断: {v.record.main_diagnosis}",
        f"    描述: {v.constraint_description}",
        f"    实际值: {v.actual_value}",
        f"    建议: {v.suggestion}",
    ]
    return "\n".join(lines)


def format_record_summary(record: AdmissionRecord, violations: List[ConstraintViolation]) -> str:
    """
    格式化单条记录的违规摘要

    Args:
        record: AdmissionRecord 实例
        violations: 该记录的违规列表

    Returns:
        str: 格式化后的摘要
    """
    if not violations:
        return f"患者 {record.patient_id}: ✓ 无违规"

    severity_counts = defaultdict(int)
    for v in violations:
        severity_counts[v.severity] += 1

    parts = []
    if severity_counts.get('critical'):
        parts.append(f"🔴严重{severity_counts['critical']}条")
    if severity_counts.get('warning'):
        parts.append(f"🟡警告{severity_counts['warning']}条")
    if severity_counts.get('info'):
        parts.append(f"🔵提示{severity_counts['info']}条")

    return f"患者 {record.patient_id}: {' '.join(parts)}"


# ============================================================
# 医师/科室聚合分析输出
# ============================================================

def format_doctor_analysis_cli(doctor_stats: Dict[str, Any], department_stats: Dict[str, Any]) -> str:
    """
    生成医师/科室聚合分析的CLI格式输出

    Args:
        doctor_stats: 每个医师的统计
        department_stats: 每个科室的统计

    Returns:
        str: CLI格式的文本输出
    """
    lines = []
    lines.append("\n" + "=" * 70)
    lines.append("【医师/科室聚合分析】")
    lines.append("=" * 70)

    # 科室统计
    lines.append("\n◆ 【按科室分布】")
    if department_stats:
        # 按违规率降序排序
        sorted_depts = sorted(
            department_stats.values(),
            key=lambda x: -x['violation_rate']
        )

        for dept_stats in sorted_depts:
            dept = dept_stats['department']
            total_patients = dept_stats['total_patients']
            patients_with_violations = dept_stats['patients_with_violations']
            violation_rate = dept_stats['violation_rate']
            total_violations = dept_stats['total_violations']
            doctor_count = dept_stats['doctor_count']

            rate_bar = _generate_rate_bar(violation_rate)
            lines.append(f"\n  ┌{'─' * 50}┐")
            lines.append(f"  │ 科室: {dept:<40} │")
            lines.append(f"  │ 违规率: {rate_bar} {violation_rate:>5.1f}%{' ' * (20 - len(rate_bar))}│")
            lines.append(f"  │ 患者数: {total_patients:<10} 违规患者: {patients_with_violations:<8} 总违规: {total_violations:<8} │")
            lines.append(f"  │ 医师数: {doctor_count:<10} {' ' * 40} │")
            lines.append(f"  └{'─' * 50}┘")

            # 违规类型分布
            if dept_stats['violation_types']:
                lines.append(f"      违规类型分布:")
                for vt, count in sorted(dept_stats['violation_types'].items(), key=lambda x: -x[1])[:3]:
                    lines.append(f"        - {vt}: {count}条")
    else:
        lines.append("  （无科室统计数据）")

    # 医师排名
    lines.append("\n◆ 【医师违规率排名】")
    doctor_ranking = sorted(
        doctor_stats.values(),
        key=lambda x: (-x['violation_rate'], -x['total_violations'])
    )

    for i, doc in enumerate(doctor_ranking[:15], 1):  # 最多显示前15名
        doctor_name = doc['doctor_name']
        dept = doc['department']
        violation_rate = doc['violation_rate']
        total_patients = doc['total_patients']
        patients_with_violations = doc['patients_with_violations']
        total_violations = doc['total_violations']

        rate_bar = _generate_rate_bar(violation_rate)
        lines.append(f"\n  {i:2}. {doctor_name} ({dept})")
        lines.append(f"      违规率: {rate_bar} {violation_rate:>5.1f}%")
        lines.append(f"      患者: {total_patients}人 | 违规患者: {patients_with_violations}人 | 总违规: {total_violations}条")

        # Top违规类型
        if doc['top_violation_types']:
            top_types = ", ".join([f"{t['constraint_name']}({t['count']}条)" for t in doc['top_violation_types']])
            lines.append(f"      Top违规: {top_types}")

    if len(doctor_ranking) > 15:
        lines.append(f"\n  ... 还有 {len(doctor_ranking) - 15} 名医师未显示")

    return "\n".join(lines)


def format_doctor_analysis_json(doctor_stats: Dict[str, Any], department_stats: Dict[str, Any]) -> str:
    """
    生成医师/科室聚合分析的JSON格式输出

    Args:
        doctor_stats: 每个医师的统计
        department_stats: 每个科室的统计

    Returns:
        str: JSON格式字符串
    """
    import json

    result = {
        "report_type": "医师/科室聚合分析",
        "department_stats": list(department_stats.values()),
        "doctor_ranking": [
            {
                'doctor_name': d['doctor_name'],
                'department': d['department'],
                'violation_rate': d['violation_rate'],
                'total_patients': d['total_patients'],
                'patients_with_violations': d['patients_with_violations'],
                'total_violations': d['total_violations'],
                'top_violation_types': d['top_violation_types']
            }
            for d in sorted(doctor_stats.values(), key=lambda x: -x['violation_rate'])
        ]
    }

    return json.dumps(result, ensure_ascii=False, indent=2)


def _generate_rate_bar(rate: float, max_width: int = 20) -> str:
    """
    生成违规率可视化条形图

    Args:
        rate: 违规率（0-100）
        max_width: 最大宽度

    Returns:
        str: 条形图字符串
    """
    filled = int(rate / 100 * max_width)
    empty = max_width - filled

    # 根据违规率选择颜色标记
    if rate >= 50:
        bar = '🔴' * filled + '⚪' * empty
    elif rate >= 20:
        bar = '🟡' * filled + '⚪' * empty
    else:
        bar = '🟢' * filled + '⚪' * empty

    return bar


def export_html_report(violations: List[ConstraintViolation], output_path: str, total_records: int = 0) -> None:
    """
    导出独立HTML报告文件

    Args:
        violations: 约束违反列表
        output_path: 输出文件路径
        total_records: 总记录数（可选，用于计算违规率）
    """
    from datetime import datetime

    summary = aggregate_by_constraint(violations)
    by_severity = aggregate_by_severity(violations)
    by_record = aggregate_by_record(violations)

    records_with_violations = len(set(v.record.patient_id for v in violations)) if violations else 0
    violation_rate = round(records_with_violations / total_records * 100, 2) if total_records > 0 else 0

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>入院记录CSP逻辑验证报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Microsoft YaHei", sans-serif; background: #f5f7fa; color: #333; line-height: 1.6; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #1a5276, #2980b9); color: white; padding: 30px; border-radius: 12px; margin-bottom: 24px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; }}
        .header .subtitle {{ opacity: 0.9; font-size: 14px; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 24px; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); text-align: center; }}
        .stat-card .value {{ font-size: 36px; font-weight: bold; color: #1a5276; }}
        .stat-card .label {{ color: #666; font-size: 14px; margin-top: 4px; }}
        .stat-card.critical {{ border-left: 4px solid #dc3545; }}
        .stat-card.warning {{ border-left: 4px solid #ffc107; }}
        .stat-card.info {{ border-left: 4px solid #17a2b8; }}
        .section {{ background: white; border-radius: 10px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .section h2 {{ font-size: 20px; color: #1a5276; margin-bottom: 16px; padding-bottom: 10px; border-bottom: 2px solid #eee; }}
        .severity-tabs {{ display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap; }}
        .severity-tab {{ padding: 8px 16px; border-radius: 20px; cursor: pointer; font-size: 14px; border: none; transition: all 0.3s; }}
        .severity-tab.critical {{ background: #dc3545; color: white; }}
        .severity-tab.warning {{ background: #ffc107; color: #333; }}
        .severity-tab.info {{ background: #17a2b8; color: white; }}
        .severity-tab.active {{ transform: scale(1.05); box-shadow: 0 2px 8px rgba(0,0,0,0.2); }}
        .severity-section {{ display: none; }}
        .severity-section.active {{ display: block; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
        th, td {{ padding: 12px 16px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #f8f9fa; font-weight: 600; color: #1a5276; }}
        tr:hover {{ background: #f8f9fa; }}
        .severity-badge {{ display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 500; }}
        .severity-badge.critical {{ background: #dc3545; color: white; }}
        .severity-badge.warning {{ background: #ffc107; color: #333; }}
        .severity-badge.info {{ background: #17a2b8; color: white; }}
        .patient-section {{ margin-bottom: 24px; padding: 16px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #2980b9; }}
        .patient-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
        .patient-header h3 {{ font-size: 16px; color: #1a5276; }}
        .violation-item {{ background: white; padding: 12px 16px; border-radius: 6px; margin-bottom: 8px; border-left: 3px solid #ccc; }}
        .violation-item.critical {{ border-left-color: #dc3545; }}
        .violation-item.warning {{ border-left-color: #ffc107; }}
        .violation-item.info {{ border-left-color: #17a2b8; }}
        .violation-title {{ font-weight: 600; margin-bottom: 6px; display: flex; align-items: center; gap: 8px; }}
        .violation-detail {{ font-size: 13px; color: #555; margin-top: 6px; }}
        .violation-detail strong {{ color: #333; }}
        .suggestion {{ background: #e8f4f8; padding: 10px 12px; border-radius: 6px; margin-top: 8px; font-size: 13px; color: #1a5276; }}
        .chart-section {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }}
        .bar-chart {{ margin-bottom: 12px; }}
        .bar-label {{ display: flex; justify-content: space-between; margin-bottom: 4px; font-size: 13px; }}
        .bar-track {{ background: #eee; border-radius: 4px; height: 24px; overflow: hidden; }}
        .bar-fill {{ height: 100%; border-radius: 4px; transition: width 0.5s ease; }}
        .bar-fill.critical {{ background: #dc3545; }}
        .bar-fill.warning {{ background: #ffc107; }}
        .bar-fill.info {{ background: #17a2b8; }}
        .empty-state {{ text-align: center; padding: 40px; color: #666; }}
        .footer {{ text-align: center; padding: 20px; color: #999; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 入院记录CSP逻辑验证报告</h1>
            <div class="subtitle">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="value">{total_records}</div>
                <div class="label">总记录数</div>
            </div>
            <div class="stat-card critical">
                <div class="value">{records_with_violations}</div>
                <div class="label">违规患者数</div>
            </div>
            <div class="stat-card warning">
                <div class="value">{len(violations)}</div>
                <div class="label">约束违反总数</div>
            </div>
            <div class="stat-card info">
                <div class="value">{violation_rate}%</div>
                <div class="label">违规率</div>
            </div>
        </div>

        <div class="section">
            <h2>📊 约束违反分布</h2>
            <div class="chart-section">
                <div>
                    <h3 style="font-size:14px;color:#666;margin-bottom:12px;">按约束类型</h3>
                    {''.join(_generate_constraint_bar(name, count, _get_constraint_severity(name)) for name, count in sorted(summary['by_constraint'].items(), key=lambda x: -x[1]))}
                </div>
                <div>
                    <h3 style="font-size:14px;color:#666;margin-bottom:12px;">按严重程度</h3>
                    {''.join(_generate_severity_bar(sev, cnt) for sev, cnt in summary['by_severity'].items())}
                </div>
            </div>
        </div>

        <div class="section">
            <h2>📋 违规明细</h2>
            <div class="severity-tabs">
                <button class="severity-tab critical active" onclick="showSeverity('critical')">🔴 严重 ({len(by_severity.get('critical', {}))}人)</button>
                <button class="severity-tab warning" onclick="showSeverity('warning')">🟡 警告 ({len(by_severity.get('warning', {}))}人)</button>
                <button class="severity-tab info" onclick="showSeverity('info')">🔵 提示 ({len(by_severity.get('info', {}))}人)</button>
            </div>
            {''.join(_generate_severity_section(sev, patients) for sev, patients in by_severity.items() if patients)}
        </div>
    </div>

    <script>
        function showSeverity(severity) {{
            document.querySelectorAll('.severity-section').forEach(s => s.classList.remove('active'));
            document.querySelectorAll('.severity-tab').forEach(t => t.classList.remove('active'));
            document.getElementById('severity-' + severity).classList.add('active');
            document.querySelector('.severity-tab.' + severity).classList.add('active');
        }}
    </script>

    <div class="footer">
        <p>由入院记录CSP逻辑验证器生成 | 数据源: {total_records}条入院记录</p>
    </div>
</body>
</html>"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)


def _generate_constraint_bar(name: str, count: int, severity: str) -> str:
    max_count = max(count, 1)
    width = min(100, count * 100 / max_count if count > 0 else 0)
    color_class = severity
    return f"""
        <div class="bar-chart">
            <div class="bar-label">
                <span>{name}</span>
                <span>{count}条</span>
            </div>
            <div class="bar-track">
                <div class="bar-fill {color_class}" style="width:{width}%"></div>
            </div>
        </div>"""


def _generate_severity_bar(severity: str, count: int) -> str:
    total = sum(v for v in [len(v) for v in []]) + count
    width = min(100, count * 100 / max(total, 1))
    color_class = severity
    label = {'critical': '严重', 'warning': '警告', 'info': '提示'}.get(severity, severity)
    return f"""
        <div class="bar-chart">
            <div class="bar-label">
                <span>{label} ({count}条)</span>
            </div>
            <div class="bar-track">
                <div class="bar-fill {color_class}" style="width:{width}%"></div>
            </div>
        </div>"""


def _generate_severity_section(severity: str, patients: Dict[str, List[ConstraintViolation]]) -> str:
    if not patients:
        return ''
    label = {'critical': '严重', 'warning': '警告', 'info': '提示'}.get(severity, severity)
    patient_items = []
    for patient_id, patient_violations in patients.items():
        record = patient_violations[0].record
        violation_items = []
        for v in patient_violations:
            detail_parts = _build_violation_detail_parts(v)
            correction = generate_correction_suggestion(v)
            violation_items.append(f"""
                <div class="violation-item {v.severity}">
                    <div class="violation-title">
                        <span class="severity-badge {v.severity}">{v.severity}</span>
                        {v.constraint_name}
                    </div>
                    <div class="violation-detail">
                        <div><strong>主诊断:</strong> {record.main_diagnosis}</div>
                        <div><strong>违规类型:</strong> {detail_parts['violation_type']}</div>
                        <div><strong>期望行为:</strong> {detail_parts['expected']}</div>
                        <div><strong>实际情况:</strong> {detail_parts['actual']}</div>
                    </div>
                    <div class="suggestion">💡 整改建议: {correction}</div>
                </div>""")
        patient_items.append(f"""
            <div class="patient-section">
                <div class="patient-header">
                    <h3>👤 患者ID: {patient_id}</h3>
                    <span>年龄: {record.age}岁 | 性别: {record.gender} | 主诊断: {record.main_diagnosis}</span>
                </div>
                {"".join(violation_items)}
            </div>""")
    return f"""
        <div id="severity-{severity}" class="severity-section{' active' if severity == 'critical' else ''}">
            {''.join(patient_items)}
        </div>"""


def _get_constraint_severity(constraint_name: str) -> str:
    severity_map = {
        '主诊断-必做检查': 'warning',
        '性别-诊断互斥': 'critical',
        '年龄-疾病谱': 'critical',
        '主诊断-手术匹配': 'warning',
        '主诊断-既往史': 'info',
        '手术-麻醉方式': 'warning',
    }
    return severity_map.get(constraint_name, 'warning')


def export_csv_report(violations: List[ConstraintViolation], output_path: str) -> None:
    """
    导出CSV格式违规明细报告

    Args:
        violations: 约束违反列表
        output_path: 输出文件路径
    """
    import csv

    if not violations:
        # 即使无违规也写入表头
        with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['patient_id', 'constraint_type', 'severity', 'description', 'suggestion'])
        return

    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        # 写入表头
        writer.writerow(['patient_id', 'constraint_type', 'severity', 'description', 'suggestion'])

        # 写入数据行
        for v in violations:
            severity_info = get_severity_info(v.severity)
            correction = generate_correction_suggestion(v)

            # 构建人类可读描述
            description = (
                f"患者{v.record.patient_id}主诊断为「{v.record.main_diagnosis}」，"
                f"但{v.constraint_description}；实际值为：{v.actual_value}"
            )

            writer.writerow([
                v.record.patient_id,
                v.constraint_name,
                severity_info['label'],
                description,
                correction
            ])


def aggregate_by_doctor_and_format(
    records: List[AdmissionRecord],
    violations: List[ConstraintViolation]
) -> Dict[str, Any]:
    """
    按医师聚合违规数据并生成所有格式的输出

    Args:
        records: AdmissionRecord 列表
        violations: 约束违反列表

    Returns:
        Dict containing all formatted outputs
    """
    from src.engine import CSPEngine

    engine = CSPEngine()
    analysis_result = engine.aggregate_by_doctor(records, violations)

    return {
        'doctor_stats': analysis_result['doctor_stats'],
        'department_stats': analysis_result['department_stats'],
        'doctor_ranking': analysis_result['doctor_ranking'],
        'high_frequency_violations': analysis_result['high_frequency_violations'],
        'cli_output': format_doctor_analysis_cli(
            analysis_result['doctor_stats'],
            analysis_result['department_stats']
        ),
        'json_output': format_doctor_analysis_json(
            analysis_result['doctor_stats'],
            analysis_result['department_stats']
        )
    }
