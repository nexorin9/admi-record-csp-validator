"""
数据加载测试
测试 src/loader.py 中的数据加载和解析功能
"""
import pytest
import sys
import tempfile
import os
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
from src.models import AdmissionRecord
from src.loader import (
    load_csv,
    parse_record,
    validate_schema,
    get_schema_info,
    REQUIRED_COLUMNS,
    CSVLoadError,
    SchemaValidationError,
)


# ============================================================
# validate_schema 测试
# ============================================================
class TestValidateSchema:
    """测试 validate_schema 函数"""

    def test_valid_schema(self):
        """有效schema通过验证"""
        df = pd.DataFrame({
            'patient_id': ['P001'],
            'age': [45],
            'gender': ['男'],
            'chief_complaint': ['外伤'],
            'present_illness': ['...'],
            'past_history': [''],
            'physical_exam': [''],
            'auxiliary_exam': ['X线'],
            'main_diagnosis': ['骨折'],
            'secondary_diagnosis': [''],
            'surgery_plan': [''],
            'anesthesia_type': [''],
            'doctor_name': ['刘洋'],
            'admission_time': ['2026-01-01']
        })
        valid, errors = validate_schema(df)
        assert valid is True
        assert len(errors) == 0

    def test_missing_columns(self):
        """缺少必需列"""
        df = pd.DataFrame({
            'patient_id': ['P001'],
            'age': [45],
            # 缺少其他列
        })
        valid, errors = validate_schema(df)
        assert valid is False
        assert len(errors) > 0
        assert any('缺少必需列' in e for e in errors)

    def test_invalid_age(self):
        """age列无效数值"""
        df = pd.DataFrame({
            'patient_id': ['P001'],
            'age': ['abc'],  # 无效
            'gender': ['男'],
            'chief_complaint': ['外伤'],
            'present_illness': ['...'],
            'past_history': [''],
            'physical_exam': [''],
            'auxiliary_exam': ['X线'],
            'main_diagnosis': ['骨折'],
            'secondary_diagnosis': [''],
            'surgery_plan': [''],
            'anesthesia_type': [''],
            'doctor_name': ['刘洋'],
            'admission_time': ['2026-01-01']
        })
        valid, errors = validate_schema(df)
        assert valid is False


# ============================================================
# parse_record 测试
# ============================================================
class TestParseRecord:
    """测试 parse_record 函数"""

    def test_parse_valid_record(self):
        """解析有效记录"""
        row = {
            'patient_id': 'P001',
            'age': '45',
            'gender': '男',
            'chief_complaint': '外伤',
            'present_illness': '现病史内容',
            'past_history': '无',
            'physical_exam': '检查结果',
            'auxiliary_exam': 'X线正常',
            'main_diagnosis': '左胫骨骨折',
            'secondary_diagnosis': '',
            'surgery_plan': '切开复位内固定',
            'anesthesia_type': '全身麻醉',
            'doctor_name': '刘洋',
            'admission_time': '2026-01-01'
        }
        record = parse_record(row)
        assert record is not None
        assert record.patient_id == 'P001'
        assert record.age == 45
        assert record.gender == '男'
        assert record.main_diagnosis == '左胫骨骨折'

    def test_parse_with_defaults(self):
        """解析缺失值使用默认值"""
        row = {
            'patient_id': 'P002',
            'age': '',  # 缺失
            'gender': '',  # 缺失
            'chief_complaint': '',
            'present_illness': '',
            'past_history': '',
            'physical_exam': '',
            'auxiliary_exam': '',
            'main_diagnosis': '',
            'secondary_diagnosis': '',
            'surgery_plan': '',
            'anesthesia_type': '',
            'doctor_name': '',
            'admission_time': ''
        }
        record = parse_record(row)
        assert record is not None
        assert record.age == 0
        assert record.gender == '未知'

    def test_parse_with_nan(self):
        """解析NaN值"""
        row = {
            'patient_id': 'P003',
            'age': float('nan'),
            'gender': None,
            'chief_complaint': None,
            'present_illness': None,
            'past_history': None,
            'physical_exam': None,
            'auxiliary_exam': None,
            'main_diagnosis': None,
            'secondary_diagnosis': None,
            'surgery_plan': None,
            'anesthesia_type': None,
            'doctor_name': None,
            'admission_time': None
        }
        record = parse_record(row)
        assert record is not None

    def test_parse_invalid_age(self):
        """解析无效age"""
        row = {
            'patient_id': 'P004',
            'age': 'not_a_number',
            'gender': '男',
            'chief_complaint': '外伤',
            'present_illness': '...',
            'past_history': '',
            'physical_exam': '',
            'auxiliary_exam': '',
            'main_diagnosis': '骨折',
            'secondary_diagnosis': '',
            'surgery_plan': '',
            'anesthesia_type': '',
            'doctor_name': '刘洋',
            'admission_time': '2026-01-01'
        }
        record = parse_record(row)
        # 应该能处理并使用默认值
        assert record is not None


# ============================================================
# load_csv 测试
# ============================================================
class TestLoadCSV:
    """测试 load_csv 函数"""

    def setup_method(self):
        """创建临时CSV文件"""
        self.temp_dir = tempfile.mkdtemp()
        self.valid_csv_path = os.path.join(self.temp_dir, "valid.csv")

        # 创建有效CSV
        data = {
            'patient_id': ['P001', 'P002'],
            'age': [45, 30],
            'gender': ['男', '女'],
            'chief_complaint': ['外伤', '胸痛'],
            'present_illness': ['...', '...'],
            'past_history': ['', ''],
            'physical_exam': ['', ''],
            'auxiliary_exam': ['X线', '心电图'],
            'main_diagnosis': ['骨折', '心梗'],
            'secondary_diagnosis': ['', ''],
            'surgery_plan': ['手术', 'PCI'],
            'anesthesia_type': ['全麻', '局麻'],
            'doctor_name': ['刘洋', '周海涛'],
            'admission_time': ['2026-01-01', '2026-01-02']
        }
        df = pd.DataFrame(data)
        df.to_csv(self.valid_csv_path, index=False, encoding='utf-8-sig')

    def teardown_method(self):
        """清理临时文件"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_load_valid_csv(self):
        """加载有效CSV"""
        records, df = load_csv(self.valid_csv_path)
        assert len(records) == 2
        assert isinstance(records[0], AdmissionRecord)
        assert len(df) == 2

    def test_load_nonexistent_file(self):
        """加载不存在的文件"""
        with pytest.raises(CSVLoadError):
            load_csv("/nonexistent/path/to/file.csv")

    def test_load_empty_file(self):
        """加载空CSV"""
        empty_path = os.path.join(self.temp_dir, "empty.csv")
        with open(empty_path, 'w') as f:
            f.write("")
        with pytest.raises(CSVLoadError):
            load_csv(empty_path)

    def test_load_invalid_format(self):
        """加载无效格式文件"""
        invalid_path = os.path.join(self.temp_dir, "invalid.txt")
        with open(invalid_path, 'w') as f:
            f.write("not a csv")
        with pytest.raises(CSVLoadError):
            load_csv(invalid_path)

    def test_load_missing_columns(self):
        """加载缺少列的CSV"""
        missing_path = os.path.join(self.temp_dir, "missing.csv")
        df = pd.DataFrame({
            'patient_id': ['P001'],
            'age': [45],
            # 缺少其他必需列
        })
        df.to_csv(missing_path, index=False)
        # SchemaValidationError 被 load_csv 捕获并包装成 CSVLoadError
        with pytest.raises(CSVLoadError):
            load_csv(missing_path)

    def test_load_with_chinese_encoding(self):
        """加载带中文编码的CSV"""
        records, df = load_csv(self.valid_csv_path)
        assert len(records) == 2
        assert records[0].main_diagnosis == '骨折'

    def test_load_all_columns_present(self):
        """加载后所有必需列都存在"""
        records, df = load_csv(self.valid_csv_path)
        for col in REQUIRED_COLUMNS:
            assert col in df.columns


class TestGetSchemaInfo:
    """测试 get_schema_info 函数"""

    def test_schema_info_structure(self):
        """schema信息结构正确"""
        info = get_schema_info()
        assert 'required_columns' in info
        assert 'column_descriptions' in info
        assert len(info['required_columns']) == 14
        assert len(info['column_descriptions']) == 14

    def test_all_required_columns_described(self):
        """所有必需列都有描述"""
        info = get_schema_info()
        for col in info['required_columns']:
            assert col in info['column_descriptions']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
