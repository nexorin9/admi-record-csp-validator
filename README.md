# 入院记录CSP逻辑验证器

## 项目背景

入院记录是医疗质量控制的核心环节，涉及主诊断、手术操作、辅助检查、既往史等多个字段的逻辑关联。传统人工核查效率低、易遗漏，难以应对大批量数据的实时质控需求。

本工具将入院记录字段间的逻辑关系建模为**约束满足问题（CSP）**，通过纯规则引擎批量验证，输出不一致Ledger供质控科和医务科整改。**无LLM幻觉风险**，所有验证结果均可通过规则溯源。

### 解决的问题

- 入院记录字段逻辑错误难以批量发现
- 质控科人工核查工作量大、效率低
- 科室整改反馈缺乏量化数据支撑
- Web界面便于非技术人员操作

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI / Web                            │
│                   (Click + Flask)                           │
├─────────────────────────────────────────────────────────────┤
│   loader.py        │  engine.py      │  ledger.py          │
│   CSV加载解析       │  CSP验证引擎     │  报告生成输出        │
├─────────────────────────────────────────────────────────────┤
│                     constraints.py                          │
│                   CSP约束定义（6类规则）                      │
├─────────────────────────────────────────────────────────────┤
│                   python-constraint                         │
│                     约束求解器                               │
└─────────────────────────────────────────────────────────────┘
```

### 核心模块

| 模块 | 职责 |
|------|------|
| `src/loader.py` | CSV文件加载、字段解析、Schema验证 |
| `src/constraints.py` | CSP约束定义（6类16条具体规则） |
| `src/engine.py` | 批量验证引擎、科室聚合分析 |
| `src/ledger.py` | 多格式报告生成（CLI/JSON/HTML/CSV） |
| `src/cli.py` | Click命令行入口 |
| `src/web.py` | Flask Web服务 |

## 功能特性

- **CSP约束建模**：将入院记录字段逻辑关系建模为约束满足问题
- **批量验证**：支持批量验证入院记录CSV文件
- **多种输出格式**：CLI文本、JSON、HTML报告、CSV明细
- **Web界面**：上传CSV并在线查看验证结果
- **Ledger输出**：生成违规明细台账，支持按患者、按约束类型、按科室聚合
- **科室聚合分析**：按医师/科室统计违规情况，识别高频违规类型
- **严重程度分级**：critical/warning/info 三级分级
- **整改建议**：自动生成整改建议文本

## 约束规则详解

### 规则1：主诊断→必做检查
| 主诊断类型 | 必做检查 |
|-----------|---------|
| 骨折 | X线 或 CT |
| 肺炎 | 胸片 或 血常规 |
| 急性心梗 | 心肌酶 或 心电图 |

**严重程度**：warning（检查项目缺失）

### 规则2：性别→诊断互斥
| 性别 | 禁止诊断关键词 |
|------|---------------|
| 男性 | 妊娠、怀孕、宫内、产科 |
| 女性 | 前列腺 |

**严重程度**：critical（临床逻辑错误）

### 规则3：年龄→疾病谱约束
| 年龄段 | 禁止主诊断 |
|--------|-----------|
| 儿童（<14岁） | 急性心肌梗死 |
| 老年人（>65岁） | 先天性疾病 |

**严重程度**：critical（不符合疾病谱分布）

### 规则4：主诊断→手术操作匹配
| 主诊断类型 | 期望手术类型 |
|-----------|------------|
| 骨折 | 骨科手术、外科手术、内固定、闭合复位 |
| 眼科疾病 | 眼科手术、剥切、摘除、晶体 |

**严重程度**：warning（检查项目缺失）

### 规则5：主诊断→既往史一致性
| 主诊断 | 期望既往史 |
|--------|----------|
| 糖尿病 | 糖尿病相关既往史 |
| 高血压 | 高血压相关既往史 |

**严重程度**：info（关联性弱）

### 规则6：手术→麻醉方式约束
| 手术类型 | 期望麻醉方式 |
|---------|------------|
| 重大手术（全麻） | 全身麻醉 |

**严重程度**：critical（手术安全必填项）

## 安装

```bash
# 克隆项目
git clone <repository-url>
cd admi-record-csp-validator

# 安装依赖
pip install -r requirements.txt

# 生成测试数据（可选）
python -m scripts.generate_mock_data
```

## 详细使用示例

### CLI验证命令

```bash
# 基础验证（输出到stdout）
python -m src.cli validate --input data/mock_admission_records.csv

# 输出JSON格式到文件
python -m src.cli validate --input data/mock_admission_records.csv --output result.json --format json

# 导出HTML报告
python -m src.cli validate --input data/mock_admission_records.csv --output report.html --format html

# 仅显示摘要（不显示明细）
python -m src.cli validate --input data/mock_admission_records.csv --summary

# 指定输出格式（cli/json/html）
python -m src.cli validate --input data/mock_admission_records.csv --format cli
python -m src.cli validate --input data/mock_admission_records.csv --format json
python -m src.cli validate --input data/mock_admission_records.csv --output report.html --format html
```

### CLI帮助命令

```bash
# 查看全局帮助
python -m src.cli --help

# 查看版本
python -m src.cli --version

# 查看validate命令帮助
python -m src.cli validate --help

# 查看使用示例
python -m src.cli examples
```

### Web服务

```bash
# 启动Web服务（默认端口5000）
python -m src.cli serve

# 指定端口和主机
python -m src.cli serve --port 8080 --host 0.0.0.0
```

访问 http://127.0.0.1:5000 ，上传CSV文件进行验证。

### 便捷入口（main.py）

```bash
# 验证CSV
python main.py validate --input data/mock_admission_records.csv

# 启动服务
python main.py serve --port 5000
```

## CSV数据格式

### 必填字段

| 字段名 | 说明 | 示例 |
|--------|------|------|
| patient_id | 患者唯一标识 | P001 |
| age | 年龄（岁） | 65 |
| gender | 性别 | 男/女 |
| chief_complaint | 主诉 | 右腿疼痛活动受限2小时 |
| present_illness | 现病史 | 患者2小时前因车祸受伤... |
| past_history | 既往史 | 糖尿病史5年，口服二甲双胍 |
| physical_exam | 体格检查 | 右下肢肿胀、畸形... |
| auxiliary_exam | 辅助检查 | X线检查示右胫骨骨折 |
| main_diagnosis | 主诊断 | 右胫骨骨折 |
| secondary_diagnosis | 副诊断（可选） | 2型糖尿病 |
| surgery_plan | 手术计划（可选） | 右胫骨骨折闭合复位内固定术 |
| anesthesia_type | 麻醉方式（可选） | 全身麻醉 |
| doctor_name | 医师姓名 | 刘洋 |
| admission_time | 入院时间 | 2024-01-15 09:30:00 |

### CSV示例

```csv
patient_id,age,gender,chief_complaint,present_illness,past_history,physical_exam,auxiliary_exam,main_diagnosis,secondary_diagnosis,surgery_plan,anesthesia_type,doctor_name,admission_time
P001,45,男,右腿疼痛活动受限2小时,患者2小时前因车祸受伤…,无特殊,右下肢肿胀畸形,右胫骨骨折,X线检查示右胫骨骨折,,骨科医生A,2024-01-15 09:30:00
P002,72,女,胸闷心悸1小时,患者1小时前出现胸闷…,高血压史10年,心律不齐,急性前壁心肌梗死,冠脉支架植入术,全身麻醉,心内科医生B,2024-01-15 10:00:00
```

## 输出格式说明

### CLI输出结构

```
========== 验证结果摘要 ==========
总记录数：130
违反约束记录数：28
违规率：21.5%
合规记录数：102

按严重程度分布：
🔴 严重：7 (5.4%)
🟡 警告：19 (14.6%)
🔵 提示：2 (1.5%)

按约束类型分布：
骨折主诊→骨科/外科手术：12
手术→麻醉方式（全麻要求）：2
...
```

### JSON输出结构

```json
{
  "total_records": 130,
  "total_violations": 28,
  "violation_rate": "21.5%",
  "compliant_records": 102,
  "severity_summary": {
    "critical": 7,
    "warning": 19,
    "info": 2
  },
  "violations": [
    {
      "patient_id": "P004",
      "constraint_type": "主诊断-必做检查-骨折",
      "severity": "warning",
      "description": "患者P004主诊断为「右胫骨骨折」，但主诊断为骨折，但未开X线/CT检查",
      "actual_value": "主诊断: 右胫骨骨折, 辅助检查: ",
      "suggestion": "建议补充X线或CT检查，明确骨折类型及部位"
    }
  ]
}
```

### HTML报告

生成的HTML报告包含：
- 执行时间、数据来源
- 摘要统计卡片
- 按约束类型分布柱状图
- 按严重程度分组的违规明细表
- 每条违规的整改建议
- 导出CSV功能

## 输出严重程度说明

| 级别 | 标签 | 说明 | 示例 |
|------|------|------|------|
| critical | 严重 | 临床逻辑错误，需立即整改 | 男性患者有妊娠诊断 |
| warning | 警告 | 检查项目缺失，应补充 | 骨折患者未开X线 |
| info | 提示 | 关联性较弱，建议关注 | 糖尿病患者无既往史记录 |

## 测试与验证

```bash
# 运行单元测试
pytest tests/ -v

# 生成模拟数据
python -m scripts.generate_mock_data

# 端到端验证
python -m src.cli validate --input data/mock_admission_records.csv --format cli
```

## 目录结构

```
admi-record-csp-validator/
├── README.md              # 本文件
├── requirements.txt       # 依赖清单
├── main.py               # 便捷入口
├── buymeacoffee.png      # 打赏图片
├── data/                  # 数据目录
│   └── mock_admission_records.csv  # 示例数据
├── scripts/              # 脚本目录
│   └── generate_mock_data.py       # 模拟数据生成
├── src/                  # 源代码
│   ├── __init__.py
│   ├── cli.py            # CLI入口
│   ├── web.py            # Web入口
│   ├── models.py         # 数据模型
│   ├── loader.py         # 数据加载
│   ├── engine.py         # 验证引擎
│   ├── constraints.py    # 约束定义
│   └── ledger.py         # 报告生成
├── templates/            # HTML模板
│   ├── index.html        # 上传界面
│   └── ledger.html       # Ledger展示
└── tests/                # 测试文件
    ├── test_constraints.py
    ├── test_engine.py
    ├── test_loader.py
    └── test_ledger.py
```

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
