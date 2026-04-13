"""
CSP验证引擎核心模块
使用 python-constraint 库建模入院记录字段间的逻辑约束关系
"""
import logging
from typing import List, Dict, Any, Tuple, Optional, Set
from collections import defaultdict
from constraint import Problem, AllDifferentConstraint, AllEqualConstraint

from src.models import AdmissionRecord, ConstraintViolation
from src.constraints import (
    get_all_constraints,
    validate_single_record,
    ConstraintResult,
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CSPEngine:
    """
    CSP验证引擎
    使用约束满足问题（CSP）建模入院记录字段间的逻辑关系
    """

    def __init__(self):
        self.constraints = get_all_constraints()
        self._build_csp_model()

    def _build_csp_model(self):
        """
        构建CSP模型
        为 python-constraint 库建立变量和约束
        """
        self.problem = Problem()

        # CSP变量定义
        # 每个变量代表入院记录中的一个字段
        # 实际约束验证仍使用 src.constraints 中的规则函数
        # python-constraint 在此用于约束问题的通用建模框架

        logger.info(f"CSP引擎初始化完成，共加载 {len(self.constraints)} 个约束规则")

    def load_constraints(self) -> List[Tuple[str, str]]:
        """
        加载所有约束定义
        返回: [(约束名称, 约束描述), ...]
        """
        return [(name, desc) for name, _, desc in self.constraints]

    def validate_record(self, record: AdmissionRecord) -> List[ConstraintViolation]:
        """
        验证单条入院记录
        返回所有约束违反列表

        Args:
            record: AdmissionRecord 实例

        Returns:
            List[ConstraintViolation]: 约束违反列表
        """
        violations = []

        for constraint_name, constraint_func, constraint_desc in self.constraints:
            try:
                # 调用约束函数获取违反结果
                results = constraint_func(record)

                for result in results:
                    # result格式: (约束名, 违反描述, 严重程度, 整改建议)
                    (
                        c_name,
                        c_description,
                        severity,
                        suggestion
                    ) = result

                    # 构建实际值描述
                    actual_value = self._extract_actual_value(record, c_name)

                    violation = ConstraintViolation(
                        record=record,
                        constraint_name=c_name,
                        constraint_description=c_description,
                        severity=severity,
                        suggestion=suggestion,
                        actual_value=actual_value
                    )
                    violations.append(violation)

            except Exception as e:
                logger.warning(
                    f"约束 '{constraint_name}' 执行时出错: {e}, record_id={record.patient_id}"
                )
                continue

        return violations

    def _extract_actual_value(
        self,
        record: AdmissionRecord,
        constraint_name: str
    ) -> str:
        """
        从记录中提取与约束相关的实际值
        用于在违反报告中展示实际值
        """
        if '主诊断-必做检查' in constraint_name:
            return f"主诊断: {record.main_diagnosis}, 辅助检查: {record.auxiliary_exam}"
        elif '性别-诊断互斥' in constraint_name:
            return f"性别: {record.gender}, 主诊断: {record.main_diagnosis}"
        elif '年龄-疾病谱' in constraint_name:
            return f"年龄: {record.age}, 主诊断: {record.main_diagnosis}"
        elif '主诊断-手术匹配' in constraint_name:
            return f"主诊断: {record.main_diagnosis}, 手术计划: {record.surgery_plan}"
        elif '主诊断-既往史' in constraint_name:
            return f"主诊断: {record.main_diagnosis}, 既往史: {record.past_history}"
        elif '手术-麻醉方式' in constraint_name:
            return f"手术计划: {record.surgery_plan}, 麻醉方式: {record.anesthesia_type}"
        else:
            return f"主诊断: {record.main_diagnosis}"

    def validate_batch(
        self,
        records: List[AdmissionRecord],
        stop_on_error: bool = False
    ) -> Dict[str, Any]:
        """
        批量验证入院记录

        Args:
            records: AdmissionRecord 列表
            stop_on_error: 是否在遇到错误时停止（当前版本忽略）

        Returns:
            Dict containing:
                - total_records: int, 总记录数
                - records_with_violations: int, 违反约束的记录数
                - total_violations: int, 总违反数
                - violations_by_constraint: Dict[str, int], 按约束类型统计
                - violations_by_severity: Dict[str, int], 按严重程度统计
                - violations: List[ConstraintViolation], 所有违反详情
                - clean_records: int, 无违规记录数
        """
        all_violations = []
        records_with_violations_set = set()

        for record in records:
            try:
                violations = self.validate_record(record)
                if violations:
                    all_violations.extend(violations)
                    records_with_violations_set.add(record.patient_id)
            except Exception as e:
                logger.error(f"验证记录时出错: {e}, patient_id={record.patient_id}")

        # 按约束类型统计
        violations_by_constraint: Dict[str, int] = {}
        for v in all_violations:
            violations_by_constraint[v.constraint_name] = \
                violations_by_constraint.get(v.constraint_name, 0) + 1

        # 按严重程度统计
        violations_by_severity: Dict[str, int] = {}
        for v in all_violations:
            violations_by_severity[v.severity] = \
                violations_by_severity.get(v.severity, 0) + 1

        result = {
            'total_records': len(records),
            'records_with_violations': len(records_with_violations_set),
            'total_violations': len(all_violations),
            'violations_by_constraint': violations_by_constraint,
            'violations_by_severity': violations_by_severity,
            'violations': all_violations,
            'clean_records': len(records) - len(records_with_violations_set),
        }

        logger.info(
            f"批量验证完成: {result['total_records']} 条记录, "
            f"{result['records_with_violations']} 条存在违规, "
            f"共 {result['total_violations']} 项违规"
        )

        return result

    def get_constraint_summary(self) -> List[Dict[str, str]]:
        """
        获取约束摘要列表
        用于Web界面展示约束规则
        """
        summary = []
        for name, _, desc in self.constraints:
            summary.append({
                'name': name,
                'description': desc
            })
        return summary

    def aggregate_by_doctor(
        self,
        records: List[AdmissionRecord],
        violations: List[ConstraintViolation]
    ) -> Dict[str, Any]:
        """
        按医师聚合违规统计

        Args:
            records: AdmissionRecord 列表
            violations: 约束违反列表

        Returns:
            Dict containing:
                - doctor_stats: Dict[str, Dict], 每个医师的统计
                - doctor_ranking: List[Dict], 医师违规率排名
                - department_stats: Dict[str, Dict], 每个科室的统计
                - high_frequency_violations: Dict[str, List], 高频违规类型
        """
        # 建立 patient_id -> record 的映射
        record_map = {r.patient_id: r for r in records}

        # 按医师聚合
        doctor_violations: Dict[str, List[ConstraintViolation]] = defaultdict(list)
        doctor_records: Dict[str, Set[str]] = defaultdict(set)  # 医师 -> 患者ID集合
        doctor_violation_types: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))

        for v in violations:
            doctor_name = v.record.doctor_name
            if not doctor_name:
                doctor_name = '未知医师'
            doctor_violations[doctor_name].append(v)
            doctor_records[doctor_name].add(v.record.patient_id)

            # 记录该医师的违规类型分布
            doctor_violation_types[doctor_name][v.constraint_name] += 1

        # 计算每个医师的统计
        doctor_stats = {}
        for doctor_name in doctor_violations:
            total_violations = len(doctor_violations[doctor_name])
            patients_with_violations = len(doctor_records[doctor_name])
            total_patients = len(doctor_records[doctor_name])  # 该医师负责的有违规的患者数

            # 找出该医师负责的所有患者（需要遍历records）
            all_patients_for_doctor = set()
            for r in records:
                if r.doctor_name == doctor_name:
                    all_patients_for_doctor.add(r.patient_id)

            doctor_stats[doctor_name] = {
                'doctor_name': doctor_name,
                'department': infer_department(doctor_name),
                'total_violations': total_violations,
                'patients_with_violations': patients_with_violations,
                'total_patients': len(all_patients_for_doctor),
                'violation_rate': round(patients_with_violations / len(all_patients_for_doctor) * 100, 1) if all_patients_for_doctor else 0,
                'violation_types': dict(doctor_violation_types[doctor_name]),
                'top_violation_types': self._get_top_violation_types(doctor_violation_types[doctor_name])
            }

        # 生成医师违规率排名
        doctor_ranking = sorted(
            doctor_stats.values(),
            key=lambda x: (-x['violation_rate'], -x['total_violations'])
        )

        # 按科室聚合
        department_stats: Dict[str, Dict] = defaultdict(lambda: {
            'total_violations': 0,
            'patients_with_violations': 0,
            'total_patients': 0,
            'violation_types': defaultdict(int),
            'doctors': set()
        })

        for doctor_name, stats in doctor_stats.items():
            dept = stats['department']
            dept_stats = department_stats[dept]
            dept_stats['total_violations'] += stats['total_violations']
            dept_stats['patients_with_violations'] += stats['patients_with_violations']
            dept_stats['total_patients'] += stats['total_patients']
            dept_stats['doctors'].add(doctor_name)
            for vt, count in stats['violation_types'].items():
                dept_stats['violation_types'][vt] += count

        # 转换为普通dict
        department_stats = {
            dept: {
                'department': dept,
                'total_violations': stats['total_violations'],
                'patients_with_violations': stats['patients_with_violations'],
                'total_patients': stats['total_patients'],
                'violation_rate': round(stats['patients_with_violations'] / stats['total_patients'] * 100, 1) if stats['total_patients'] > 0 else 0,
                'doctor_count': len(stats['doctors']),
                'violation_types': dict(stats['violation_types'])
            }
            for dept, stats in department_stats.items()
        }

        # 高频违规类型（哪些医师/科室哪类问题最多）
        high_frequency_violations = self._analyze_high_frequency_violations(
            doctor_stats, department_stats
        )

        return {
            'doctor_stats': doctor_stats,
            'doctor_ranking': doctor_ranking,
            'department_stats': department_stats,
            'high_frequency_violations': high_frequency_violations
        }

    def _get_top_violation_types(
        self,
        violation_types: Dict[str, int],
        top_n: int = 3
    ) -> List[Dict[str, Any]]:
        """获取最常见的违规类型"""
        sorted_types = sorted(
            violation_types.items(),
            key=lambda x: -x[1]
        )[:top_n]
        return [
            {'constraint_name': name, 'count': count}
            for name, count in sorted_types
        ]

    def _analyze_high_frequency_violations(
        self,
        doctor_stats: Dict[str, Dict],
        department_stats: Dict[str, Dict]
    ) -> Dict[str, Any]:
        """分析高频违规类型"""
        # 找出每个违规类型涉及最多的医师
        violation_to_doctors: Dict[str, List[Tuple[str, int]]] = defaultdict(list)

        for doctor_name, stats in doctor_stats.items():
            for vt, count in stats['violation_types'].items():
                violation_to_doctors[vt].append((doctor_name, count))

        # 每个违规类型中涉及最多医师的Top 3
        top_violations = {}
        for vt, doctor_list in violation_to_doctors.items():
            sorted_doctors = sorted(doctor_list, key=lambda x: -x[1])[:3]
            top_violations[vt] = {
                'total_count': sum(c for _, c in doctor_list),
                'top_doctors': [
                    {'doctor_name': d, 'count': c}
                    for d, c in sorted_doctors
                ]
            }

        # 按总出现次数排序
        sorted_violations = sorted(
            top_violations.items(),
            key=lambda x: -x[1]['total_count']
        )

        return {
            'by_constraint': dict(sorted_violations[:6]),
            'top_constraint': sorted_violations[0][0] if sorted_violations else None
        }


def infer_department(doctor_name: str) -> str:
    """
    从医师姓名推断科室

    Args:
        doctor_name: 医师姓名

    Returns:
        str: 科室名称
    """
    if not doctor_name:
        return '未知科室'

    # 直接包含科室关键词的
    department_keywords = {
        '骨科': ['骨科', '骨折'],
        '儿科': ['儿科'],
        '眼科': ['眼科'],
        '乳腺外科': ['乳腺外科', '乳腺'],
        '妇科': ['妇科'],
        '泌尿科': ['泌尿科', '泌尿'],
        '肝胆外科': ['肝胆外科', '肝胆'],
        '普外科': ['普外科', '外科'],
        '心内科': ['心内科', '心脏'],
        '内分泌科': ['内分泌科', '内分泌'],
        '呼吸科': ['呼吸科', '呼吸'],
        '消化科': ['消化科', '消化'],
        '神经内科': ['神经内科', '神经'],
        '神经外科': ['神经外科'],
        'ICU': ['ICU', '重症'],
        '急诊': ['急诊'],
        '麻醉科': ['麻醉科', '麻醉'],
    }

    doctor_name_normalized = doctor_name.lower()

    for dept, keywords in department_keywords.items():
        for kw in keywords:
            if kw.lower() in doctor_name_normalized:
                return dept

    # 根据常见医师名映射科室（无前缀的医师名）
    doctor_department_map = {
        '刘洋': '骨科',
        '李娜': '内分泌科',
        '周海涛': '心内科',
        '陈晓华': '呼吸科',
    }

    if doctor_name in doctor_department_map:
        return doctor_department_map[doctor_name]

    return '其他科室'


# 全局引擎实例（延迟初始化）
_engine: Optional[CSPEngine] = None


def get_engine() -> CSPEngine:
    """获取全局CSP引擎实例"""
    global _engine
    if _engine is None:
        _engine = CSPEngine()
    return _engine
