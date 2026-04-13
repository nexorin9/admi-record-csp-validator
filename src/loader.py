"""
数据加载模块
CSV数据加载、解析和结构验证
"""
import csv
import logging
from pathlib import Path
from typing import List, Optional, Tuple

import pandas as pd

from .models import AdmissionRecord

logger = logging.getLogger(__name__)

# 必需的CSV列
REQUIRED_COLUMNS = [
    'patient_id', 'age', 'gender', 'chief_complaint', 'present_illness',
    'past_history', 'physical_exam', 'auxiliary_exam', 'main_diagnosis',
    'secondary_diagnosis', 'surgery_plan', 'anesthesia_type',
    'doctor_name', 'admission_time'
]

# 列类型映射
COLUMN_DTYPES = {
    'patient_id': str,
    'age': int,
    'gender': str,
    'chief_complaint': str,
    'present_illness': str,
    'past_history': str,
    'physical_exam': str,
    'auxiliary_exam': str,
    'main_diagnosis': str,
    'secondary_diagnosis': str,
    'surgery_plan': str,
    'anesthesia_type': str,
    'doctor_name': str,
    'admission_time': str
}


class LoaderError(Exception):
    """加载器异常基类"""
    pass


class SchemaValidationError(LoaderError):
    """CSV结构验证失败"""
    pass


class CSVLoadError(LoaderError):
    """CSV文件加载失败"""
    pass


def validate_schema(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    验证CSV列结构

    Returns:
        (是否通过, 错误信息列表)
    """
    errors = []
    missing_columns = []

    # 检查必需列
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            missing_columns.append(col)

    if missing_columns:
        errors.append(f"缺少必需列: {', '.join(missing_columns)}")

    # 检查age列是否为有效数值
    if 'age' in df.columns:
        try:
            pd.to_numeric(df['age'], errors='raise').astype(int)
        except (ValueError, TypeError):
            invalid_ages = df[~pd.to_numeric(df['age'], errors='coerce').notna()]['age'].unique()
            errors.append(f"age列存在无效数值: {list(invalid_ages)[:5]}")

    return len(errors) == 0, errors


def parse_record(row: dict) -> Optional[AdmissionRecord]:
    """
    将CSV行解析为AdmissionRecord对象

    Args:
        row: CSV行字典

    Returns:
        AdmissionRecord对象，解析失败返回None
    """
    try:
        # 处理age字段
        try:
            age = int(float(row.get('age', 0)))
        except (ValueError, TypeError):
            age = 0

        # 处理缺失值和空字符串
        def safe_str(val, default=''):
            if pd.isna(val) or str(val).strip() == '':
                return default
            return str(val).strip()

        record = AdmissionRecord(
            patient_id=safe_str(row.get('patient_id'), f"UNKNOWN_{row.get('age', '0')}"),
            age=age,
            gender=safe_str(row.get('gender'), '未知'),
            chief_complaint=safe_str(row.get('chief_complaint')),
            present_illness=safe_str(row.get('present_illness')),
            past_history=safe_str(row.get('past_history')),
            physical_exam=safe_str(row.get('physical_exam')),
            auxiliary_exam=safe_str(row.get('auxiliary_exam')),
            main_diagnosis=safe_str(row.get('main_diagnosis')),
            secondary_diagnosis=safe_str(row.get('secondary_diagnosis')),
            surgery_plan=safe_str(row.get('surgery_plan')),
            anesthesia_type=safe_str(row.get('anesthesia_type')),
            doctor_name=safe_str(row.get('doctor_name')),
            admission_time=safe_str(row.get('admission_time'))
        )

        return record

    except Exception as e:
        logger.warning(f"解析记录失败: {e}, 数据: {row}")
        return None


def load_csv(filepath: str) -> Tuple[List[AdmissionRecord], pd.DataFrame]:
    """
    加载入院记录CSV文件

    Args:
        filepath: CSV文件路径

    Returns:
        (解析成功的AdmissionRecord列表, 原始DataFrame)

    Raises:
        CSVLoadError: 文件加载失败
        SchemaValidationError: CSV结构验证失败
    """
    path = Path(filepath)

    if not path.exists():
        raise CSVLoadError(f"文件不存在: {filepath}")

    if not path.is_file():
        raise CSVLoadError(f"路径不是文件: {filepath}")

    if path.suffix.lower() not in ['.csv', '.txt']:
        raise CSVLoadError(f"不支持的文件格式: {path.suffix}，仅支持CSV")

    try:
        # 尝试不同编码
        df = None
        for encoding in ['utf-8-sig', 'utf-8', 'gbk', 'gb2312', 'gb18030']:
            try:
                df = pd.read_csv(filepath, encoding=encoding, dtype=str, na_values=['', 'NA', 'N/A', 'null', 'None'])
                logger.info(f"成功使用 {encoding} 编码加载文件")
                break
            except UnicodeDecodeError:
                continue
            except Exception as e:
                break

        if df is None:
            raise CSVLoadError(f"无法读取文件，编码不受支持")

        if df.empty:
            raise CSVLoadError("CSV文件为空")

        # 验证列结构
        valid, errors = validate_schema(df)
        if not valid:
            raise SchemaValidationError(f"CSV结构验证失败: {'; '.join(errors)}")

        # 处理age列类型
        try:
            df['age'] = pd.to_numeric(df['age'], errors='coerce').fillna(0).astype(int)
        except Exception as e:
            logger.warning(f"age列类型转换警告: {e}")

        # 解析每条记录
        records = []
        failed_count = 0

        for idx, row in df.iterrows():
            record = parse_record(row.to_dict())
            if record is not None:
                records.append(record)
            else:
                failed_count += 1
                logger.warning(f"第{idx+2}行解析失败（跳过）")

        if failed_count > 0:
            logger.warning(f"共 {failed_count} 条记录解析失败")

        if not records:
            raise CSVLoadError("没有有效的记录可供验证")

        logger.info(f"成功加载 {len(records)} 条入院记录")
        return records, df

    except pd.errors.EmptyDataError:
        raise CSVLoadError("CSV文件为空")
    except pd.errors.ParserError as e:
        raise CSVLoadError(f"CSV解析错误: {e}")
    except CSVLoadError:
        raise
    except Exception as e:
        raise CSVLoadError(f"加载CSV失败: {e}")


def get_schema_info() -> dict:
    """
    获取CSV结构信息（用于CLI帮助）

    Returns:
        包含列信息和说明的字典
    """
    schema_info = {
        'required_columns': REQUIRED_COLUMNS,
        'column_descriptions': {
            'patient_id': '患者ID（唯一标识）',
            'age': '年龄（整数）',
            'gender': '性别（男/女）',
            'chief_complaint': '主诉',
            'present_illness': '现病史',
            'past_history': '既往史',
            'physical_exam': '体格检查',
            'auxiliary_exam': '辅助检查',
            'main_diagnosis': '主诊断',
            'secondary_diagnosis': '次诊断',
            'surgery_plan': '手术计划',
            'anesthesia_type': '麻醉方式',
            'doctor_name': '医师姓名',
            'admission_time': '入院时间'
        }
    }
    return schema_info
