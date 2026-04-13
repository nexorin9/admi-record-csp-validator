# Admission Record CSP Validator

## Project Background

Admission records are a core component of medical quality control, involving logical relationships between multiple fields such as primary diagnosis, surgical procedures, auxiliary examinations, and past medical history. Traditional manual review is inefficient, prone to omissions, and cannot meet the real-time quality control needs for large-scale data.

This tool models the logical relationships between admission record fields as a **Constraint Satisfaction Problem (CSP)** and uses a pure rule engine for batch validation, outputting an inconsistency ledger for the quality control department and medical affairs department to address. **No LLM hallucination risk** — all validation results can be traced back to rules.

### Problems Solved

- Logical errors in admission record fields are difficult to detect in batches
- Quality control departments have high manual review workload and low efficiency
- Department rectification feedback lacks quantitative data support
- Web interface facilitates operation by non-technical staff

## Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI / Web                            │
│                   (Click + Flask)                           │
├─────────────────────────────────────────────────────────────┤
│   loader.py        │  engine.py      │  ledger.py          │
│   CSV Loading      │  CSP Validation │  Report Generation  │
│   & Parsing        │  Engine         │  & Output           │
├─────────────────────────────────────────────────────────────┤
│                     constraints.py                          │
│                   CSP Constraint Definitions (6 rule types)  │
├─────────────────────────────────────────────────────────────┤
│                   python-constraint                         │
│                     Constraint Solver                       │
└─────────────────────────────────────────────────────────────┘
```

### Core Modules

| Module | Responsibility |
|--------|----------------|
| `src/loader.py` | CSV file loading, field parsing, schema validation |
| `src/constraints.py` | CSP constraint definitions (6 types, 16 specific rules) |
| `src/engine.py` | Batch validation engine, department aggregation analysis |
| `src/ledger.py` | Multi-format report generation (CLI/JSON/HTML/CSV) |
| `src/cli.py` | Click command-line entry point |
| `src/web.py` | Flask web service |

## Features

- **CSP Constraint Modeling**: Models logical relationships between admission record fields as constraint satisfaction problems
- **Batch Validation**: Supports batch validation of admission record CSV files
- **Multiple Output Formats**: CLI text, JSON, HTML report, CSV details
- **Web Interface**: Upload CSV and view validation results online
- **Ledger Output**: Generate violation detail ledger, supporting aggregation by patient, constraint type, and department
- **Department Aggregation Analysis**: Statistics on violations by physician/department, identifying high-frequency violation types
- **Severity Levels**: critical/warning/info three-level classification
- **Rectification Suggestions**: Auto-generate rectification suggestion text

## Constraint Rules Detail

### Rule 1: Primary Diagnosis → Required Examination
| Primary Diagnosis Type | Required Examination |
|------------------------|---------------------|
| Fracture | X-ray or CT |
| Pneumonia | Chest X-ray or Blood routine |
| Acute Myocardial Infarction | Cardiac enzymes or ECG |

**Severity**: warning (examination item missing)

### Rule 2: Gender → Diagnosis Mutual Exclusion
| Gender | Prohibited Diagnosis Keywords |
|--------|------------------------------|
| Male | Pregnancy, gestation, intrauterine, obstetric |
| Female | Prostate |

**Severity**: critical (clinical logic error)

### Rule 3: Age → Disease Spectrum Constraint
| Age Group | Prohibited Primary Diagnosis |
|-----------|------------------------------|
| Children (<14 years) | Acute myocardial infarction |
| Elderly (>65 years) | Congenital diseases |

**Severity**: critical (does not conform to disease spectrum distribution)

### Rule 4: Primary Diagnosis → Surgical Procedure Match
| Primary Diagnosis Type | Expected Surgery Type |
|------------------------|----------------------|
| Fracture | Orthopedic surgery, general surgery, internal fixation, closed reduction |
| Eye disease | Ophthalmic surgery, excision, removal, lens |

**Severity**: warning (examination item missing)

### Rule 5: Primary Diagnosis → Past History Consistency
| Primary Diagnosis | Expected Past History |
|-------------------|----------------------|
| Diabetes | Diabetes-related past history |
| Hypertension | Hypertension-related past history |

**Severity**: info (weak correlation)

### Rule 6: Surgery → Anesthesia Type Constraint
| Surgery Type | Expected Anesthesia Type |
|--------------|-------------------------|
| Major surgery (general anesthesia) | General anesthesia |

**Severity**: critical (surgery safety required field)

## Installation

```bash
# Clone the project
git clone <repository-url>
cd admi-record-csp-validator

# Install dependencies
pip install -r requirements.txt

# Generate test data (optional)
python -m scripts.generate_mock_data
```

## Detailed Usage Examples

### CLI Validation Command

```bash
# Basic validation (output to stdout)
python -m src.cli validate --input data/mock_admission_records.csv

# Output JSON format to file
python -m src.cli validate --input data/mock_admission_records.csv --output result.json --format json

# Export HTML report
python -m src.cli validate --input data/mock_admission_records.csv --output report.html --format html

# Show summary only (no details)
python -m src.cli validate --input data/mock_admission_records.csv --summary

# Specify output format (cli/json/html)
python -m src.cli validate --input data/mock_admission_records.csv --format cli
python -m src.cli validate --input data/mock_admission_records.csv --format json
python -m src.cli validate --input data/mock_admission_records.csv --output report.html --format html
```

### CLI Help Commands

```bash
# View global help
python -m src.cli --help

# View version
python -m src.cli --version

# View validate command help
python -m src.cli validate --help

# View usage examples
python -m src.cli examples
```

### Web Service

```bash
# Start web service (default port 5000)
python -m src.cli serve

# Specify port and host
python -m src.cli serve --port 8080 --host 0.0.0.0
```

Access http://127.0.0.1:5000, upload CSV file for validation.

### Convenient Entry (main.py)

```bash
# Validate CSV
python main.py validate --input data/mock_admission_records.csv

# Start service
python main.py serve --port 5000
```

## CSV Data Format

### Required Fields

| Field Name | Description | Example |
|------------|-------------|---------|
| patient_id | Patient unique identifier | P001 |
| age | Age (years) | 65 |
| gender | Gender | Male/Female |
| chief_complaint | Chief complaint | Right leg pain with limited mobility for 2 hours |
| present_illness | Present illness | Patient was injured in car accident 2 hours ago... |
| past_history | Past medical history | 5 years of diabetes, oral metformin |
| physical_exam | Physical examination | Right lower limb swelling, deformity... |
| auxiliary_exam | Auxiliary examination | X-ray shows right tibia fracture |
| main_diagnosis | Primary diagnosis | Right tibia fracture |
| secondary_diagnosis | Secondary diagnosis (optional) | Type 2 diabetes |
| surgery_plan | Surgery plan (optional) | Right tibia fracture closed reduction internal fixation |
| anesthesia_type | Anesthesia type (optional) | General anesthesia |
| doctor_name | Physician name | Liu Yang |
| admission_time | Admission time | 2024-01-15 09:30:00 |

### CSV Example

```csv
patient_id,age,gender,chief_complaint,present_illness,past_history,physical_exam,auxiliary_exam,main_diagnosis,secondary_diagnosis,surgery_plan,anesthesia_type,doctor_name,admission_time
P001,45,男,右腿疼痛活动受限2小时,患者2小时前因车祸受伤…,无特殊,右下肢肿胀畸形,右胫骨骨折,X线检查示右胫骨骨折,,骨科医生A,2024-01-15 09:30:00
P002,72,女,胸闷心悸1小时,患者1小时前出现胸闷…,高血压史10年,心律不齐,急性前壁心肌梗死,冠脉支架植入术,全身麻醉,心内科医生B,2024-01-15 10:00:00
```

## Output Format Description

### CLI Output Structure

```
========== Validation Result Summary ==========
Total records: 130
Records with violations: 28
Violation rate: 21.5%
Compliant records: 102

By severity distribution:
🔴 Critical: 7 (5.4%)
🟡 Warning: 19 (14.6%)
🔵 Info: 2 (1.5%)

By constraint type distribution:
Fracture diagnosis → Orthopedic/General surgery: 12
Surgery → Anesthesia type (general anesthesia required): 2
...
```

### JSON Output Structure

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
      "constraint_type": "Primary Diagnosis - Required Exam - Fracture",
      "severity": "warning",
      "description": "Patient P004 primary diagnosis is 'right tibia fracture', but no X-ray/CT examination ordered",
      "actual_value": "Primary diagnosis: Right tibia fracture, Auxiliary exam: ",
      "suggestion": "Recommend adding X-ray or CT to clarify fracture type and location"
    }
  ]
}
```

### HTML Report

Generated HTML report includes:
- Execution time, data source
- Summary statistics cards
- Bar chart of distribution by constraint type
- Violation details table grouped by severity
- Rectification suggestions for each violation
- Export CSV function

## Output Severity Description

| Level | Label | Description | Example |
|-------|-------|-------------|---------|
| critical | Critical | Clinical logic error, requires immediate rectification | Male patient with pregnancy diagnosis |
| warning | Warning | Examination item missing, should be supplemented | Fracture patient without X-ray ordered |
| info | Info | Weak correlation, suggested attention | Diabetic patient without past history record |

## Testing and Validation

```bash
# Run unit tests
pytest tests/ -v

# Generate mock data
python -m scripts.generate_mock_data

# End-to-end validation
python -m src.cli validate --input data/mock_admission_records.csv --format cli
```

## Directory Structure

```
admi-record-csp-validator/
├── README.md              # This file
├── requirements.txt       # Dependencies
├── main.py               # Convenient entry point
├── buymeacoffee.png      # Donation image
├── data/                  # Data directory
│   └── mock_admission_records.csv  # Sample data
├── scripts/              # Scripts directory
│   └── generate_mock_data.py       # Mock data generation
├── src/                  # Source code
│   ├── __init__.py
│   ├── cli.py            # CLI entry point
│   ├── web.py            # Web entry point
│   ├── models.py         # Data models
│   ├── loader.py         # Data loading
│   ├── engine.py         # Validation engine
│   ├── constraints.py    # Constraint definitions
│   └── ledger.py         # Report generation
├── templates/            # HTML templates
│   ├── index.html        # Upload interface
│   └── ledger.html       # Ledger display
└── tests/                # Test files
    ├── test_constraints.py
    ├── test_engine.py
    ├── test_loader.py
    └── test_ledger.py
```

## License

MIT License
