"""
入院记录数据模型
Admission Record Data Model
"""
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class AdmissionRecord:
    """入院记录数据模型"""
    patient_id: str
    age: int
    gender: str  # '男' or '女'
    chief_complaint: str  # 主诉
    present_illness: str  # 现病史
    past_history: str  # 既往史
    physical_exam: str  # 体格检查
    auxiliary_exam: str  # 辅助检查
    main_diagnosis: str  # 主诊断
    secondary_diagnosis: str  # 次诊断
    surgery_plan: str  # 手术计划
    anesthesia_type: str  # 麻醉方式
    doctor_name: str  # 医师姓名
    admission_time: str  # 入院时间

    @classmethod
    def from_dict(cls, data: dict) -> 'AdmissionRecord':
        """从字典创建AdmissionRecord对象"""
        return cls(
            patient_id=str(data.get('patient_id', '')),
            age=int(data.get('age', 0)),
            gender=str(data.get('gender', '')),
            chief_complaint=str(data.get('chief_complaint', '')),
            present_illness=str(data.get('present_illness', '')),
            past_history=str(data.get('past_history', '')),
            physical_exam=str(data.get('physical_exam', '')),
            auxiliary_exam=str(data.get('auxiliary_exam', '')),
            main_diagnosis=str(data.get('main_diagnosis', '')),
            secondary_diagnosis=str(data.get('secondary_diagnosis', '')),
            surgery_plan=str(data.get('surgery_plan', '')),
            anesthesia_type=str(data.get('anesthesia_type', '')),
            doctor_name=str(data.get('doctor_name', '')),
            admission_time=str(data.get('admission_time', ''))
        )

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'patient_id': self.patient_id,
            'age': self.age,
            'gender': self.gender,
            'chief_complaint': self.chief_complaint,
            'present_illness': self.present_illness,
            'past_history': self.past_history,
            'physical_exam': self.physical_exam,
            'auxiliary_exam': self.auxiliary_exam,
            'main_diagnosis': self.main_diagnosis,
            'secondary_diagnosis': self.secondary_diagnosis,
            'surgery_plan': self.surgery_plan,
            'anesthesia_type': self.anesthesia_type,
            'doctor_name': self.doctor_name,
            'admission_time': self.admission_time
        }


@dataclass
class ConstraintViolation:
    """约束违反记录"""
    record: AdmissionRecord
    constraint_name: str
    constraint_description: str
    severity: str  # 'critical', 'warning', 'info'
    suggestion: str
    actual_value: str

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'patient_id': self.record.patient_id,
            'constraint_name': self.constraint_name,
            'constraint_description': self.constraint_description,
            'severity': self.severity,
            'suggestion': self.suggestion,
            'actual_value': self.actual_value
        }
