"""
模拟数据生成脚本
生成测试用入院记录CSV数据
- 100条正常记录（符合所有约束）
- 30条违反约束的记录（故意构造违反）
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


def random_date():
    """生成随机日期（近30天内）"""
    days_ago = random.randint(0, 30)
    dt = datetime.now() - timedelta(days=days_ago)
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def generate_normal_records():
    """生成100条正常入院记录（符合所有约束）"""
    records = []

    # 正常骨折 + X线/CT + 骨科手术 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{i+1:03d}',
            'age': random.randint(20, 70),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '外伤后左小腿疼痛、活动受限2小时',
            'present_illness': '患者2小时前因车祸致左小腿疼痛、畸形、活动受限，无昏迷，无恶心呕吐。急诊X线示左胫骨骨折。',
            'past_history': '体健，否认高血压、糖尿病、冠心病史',
            'physical_exam': '左小腿中段肿胀、畸形，压痛阳性，可及异常活动，足趾血运好',
            'auxiliary_exam': 'X线：左胫骨骨折；CT：左胫骨平台骨折',
            'main_diagnosis': '左胫骨骨折',
            'secondary_diagnosis': '左小腿软组织损伤',
            'surgery_plan': '左胫骨骨折切开复位内固定术',
            'anesthesia_type': '全身麻醉',
            'doctor_name': random.choice(['张建国', '李明', '王强', '刘洋']),
            'admission_time': random_date()
        })

    # 正常肺炎 + 胸片 + 血常规 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{100+i+1:03d}',
            'age': random.randint(18, 80),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '发热、咳嗽咳痰5天',
            'present_illness': '患者5天前受凉后出现发热，体温38.5°C，伴咳嗽、咳黄脓痰，偶有胸痛。',
            'past_history': '吸烟史10年，否认高血压、糖尿病',
            'physical_exam': '双肺呼吸音粗，右下肺可闻及湿啰音',
            'auxiliary_exam': f'胸片：右下肺纹理增粗，见斑片影；血常规：WBC {random.randint(10,18)}×10^9/L，CRP {random.randint(30,100)}mg/L',
            'main_diagnosis': '右下肺肺炎',
            'secondary_diagnosis': '支气管炎',
            'surgery_plan': '内科保守治疗',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['陈晓华', '赵敏', '孙伟']),
            'admission_time': random_date()
        })

    # 正常心梗 + 心肌酶 + 心电图 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{200+i+1:03d}',
            'age': random.randint(45, 75),
            'gender': '男',
            'chief_complaint': '持续性胸闷、心悸2小时',
            'present_illness': '患者2小时前情绪激动后出现胸骨后压榨样疼痛，伴大汗淋漓向左肩放射，含服硝酸甘油不缓解。',
            'past_history': '高血压病史5年，吸烟史20年，否认糖尿病',
            'physical_exam': '神志清楚，面色苍白，双肺未闻及啰音，心率90次/分，律齐',
            'auxiliary_exam': f'心电图：V1-V4 ST段抬高0.2mV；心肌酶：CK-MB {random.randint(50,200)}U/L，肌钙蛋白I {random.randint(2,20)}ng/mL',
            'main_diagnosis': '急性前壁心肌梗死',
            'secondary_diagnosis': '心功能I级（Killip分级）',
            'surgery_plan': '急诊PCI术',
            'anesthesia_type': '局部麻醉+镇静',
            'doctor_name': random.choice(['周海涛', '吴斌', '郑凯']),
            'admission_time': random_date()
        })

    # 正常糖尿病 + 既往史 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{300+i+1:03d}',
            'age': random.randint(40, 70),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '口干、多饮、多尿1年，加重1周',
            'present_illness': '患者1年前无明显诱因出现口干、多饮（每日饮水约3000mL）、多尿（夜尿3-4次），未系统诊治。',
            'past_history': f'2型糖尿病病史{random.randint(1,5)}年，口服二甲双胍控制，血糖控制一般',
            'physical_exam': '体型微胖，心肺腹无异常，双下肢无水肿',
            'auxiliary_exam': f'空腹血糖{random.randint(8,15)}mmol/L，糖化血红蛋白{random.randint(7,11)}%，尿常规：葡萄糖++',
            'main_diagnosis': '2型糖尿病',
            'secondary_diagnosis': '糖尿病周围神经病变？',
            'surgery_plan': '内分泌科保守治疗',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['李娜', '王芳', '刘欢']),
            'admission_time': random_date()
        })

    # 正常高血压 + 既往史 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{400+i+1:03d}',
            'age': random.randint(50, 75),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '头晕、头痛1周',
            'present_illness': '患者1周前无明显诱因出现头晕，顶部胀痛，测血压偏高，波动在150-170/90-100mmHg。',
            'past_history': f'原发性高血压病史{random.randint(3,10)}年，长期口服硝苯地平控释片30mg qd，血压控制尚可',
            'physical_exam': 'BP 160/95mmHg，心肺腹无异常，神经系统检查阴性',
            'auxiliary_exam': f'血压监测：最高170/100mmHg；心电图：窦性心律，ST段改变',
            'main_diagnosis': '原发性高血压',
            'secondary_diagnosis': '腔隙性脑梗死？',
            'surgery_plan': '内科保守治疗，调整降压方案',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['张磊', '赵军', '杨静']),
            'admission_time': random_date()
        })

    # 正常眼科白内障 + 眼科手术 (5条)
    for i in range(5):
        records.append({
            'patient_id': f'N{500+i+1:03d}',
            'age': random.randint(55, 80),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '右眼视物模糊2年',
            'present_illness': '患者2年前无明显诱因出现右眼视力进行性下降，不伴眼痛、眼红，渐至视物不清。',
            'past_history': '体健，否认高血压、糖尿病史',
            'physical_exam': '视力：右眼0.2，左眼0.8，双眼结膜无充血，角膜透明',
            'auxiliary_exam': '眼科B超：玻璃体轻度混浊；角膜内皮计数正常',
            'main_diagnosis': '右眼老年性白内障',
            'secondary_diagnosis': '屈光不正',
            'surgery_plan': '右眼白内障超声乳化联合人工晶体植入术',
            'anesthesia_type': '表面麻醉',
            'doctor_name': random.choice(['眼科医生A', '眼科医生B']),
            'admission_time': random_date()
        })

    # 正常老年人（>65）骨折 + 骨科手术 (10条)
    for i in range(10):
        gender = random.choice(['男', '女'])
        records.append({
            'patient_id': f'N{600+i+1:03d}',
            'age': random.randint(66, 85),
            'gender': gender,
            'chief_complaint': '摔伤后右髋疼痛、活动受限1天',
            'present_illness': '患者1天前行走时不慎摔倒，右髋部着地，伤后右髋疼痛、不能站立行走。',
            'past_history': f'有高血压病史，否认糖尿病、冠心病',
            'physical_exam': '右髋部压痛，右下肢短缩外旋畸形，足趾血运好',
            'auxiliary_exam': 'X线：右股骨颈骨折',
            'main_diagnosis': '右股骨颈骨折',
            'secondary_diagnosis': '骨质疏松症',
            'surgery_plan': '右股骨颈骨折闭合复位内固定术',
            'anesthesia_type': '椎管内麻醉',
            'doctor_name': random.choice(['骨科医生A', '骨科医生B']),
            'admission_time': random_date()
        })

    # 正常儿童（5-13岁）肺炎 (10条)
    for i in range(10):
        records.append({
            'patient_id': f'N{700+i+1:03d}',
            'age': random.randint(5, 13),
            'gender': random.choice(['男', '女']),
            'chief_complaint': '发热、咳嗽3天',
            'present_illness': '患者3天前受凉后发热，体温38.8°C，咳嗽明显，咳白色粘痰，在外院口服头孢无效。',
            'past_history': '既往体健，否认食物药物过敏史',
            'physical_exam': '咽红，双肺呼吸音粗，可闻及中小水泡音',
            'auxiliary_exam': f'胸片：支气管肺炎；血常规：WBC {random.randint(12,20)}×10^9/L',
            'main_diagnosis': '支气管肺炎',
            'secondary_diagnosis': '急性上呼吸道感染',
            'surgery_plan': '儿科保守治疗',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['儿科医生A', '儿科医生B']),
            'admission_time': random_date()
        })

    # 正常女性（无前列腺诊断）(8条)
    for i in range(8):
        records.append({
            'patient_id': f'N{800+i+1:03d}',
            'age': random.randint(30, 60),
            'gender': '女',
            'chief_complaint': '体检发现子宫肌瘤3年',
            'present_illness': '患者3年前体检B超发现子宫肌瘤，约2cm，无月经改变，无腹痛腹胀，未诊治。',
            'past_history': '体健，否认高血压、糖尿病',
            'physical_exam': '腹部无压痛，妇科检查：外阴已婚式，宫颈光滑，子宫如孕40天大小',
            'auxiliary_exam': 'B超：子宫肌瘤3cm×2cm',
            'main_diagnosis': '子宫肌瘤',
            'secondary_diagnosis': '无',
            'surgery_plan': '定期复查，妇科随诊',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['妇科医生A']),
            'admission_time': random_date()
        })

    # 正常男性（无妊娠诊断）(7条)
    for i in range(7):
        records.append({
            'patient_id': f'N{900+i+1:03d}',
            'age': random.randint(25, 50),
            'gender': '男',
            'chief_complaint': '体检发现前列腺增生1周',
            'present_illness': '患者1周前体检发现前列腺增生，无尿频、尿急、尿痛、排尿困难等症状。',
            'past_history': '体健',
            'physical_exam': '前列腺II度肿大，质中，无结节',
            'auxiliary_exam': '前列腺特异性抗原正常，彩超：前列腺增大',
            'main_diagnosis': '良性前列腺增生',
            'secondary_diagnosis': '无',
            'surgery_plan': '药物治疗，口服坦索罗辛',
            'anesthesia_type': '无',
            'doctor_name': random.choice(['泌尿科医生A']),
            'admission_time': random_date()
        })

    # 正常急性阑尾炎 + 急诊手术 (5条)
    for i in range(5):
        gender = random.choice(['男', '女'])
        records.append({
            'patient_id': f'N{950+i+1:03d}',
            'age': random.randint(18, 50),
            'gender': gender,
            'chief_complaint': '转移性右下腹痛3天',
            'present_illness': '患者3天前无明显诱因出现上腹痛，后转移至右下腹，伴发热38.2°C，恶心。',
            'past_history': '体健，否认手术史',
            'physical_exam': '右下腹麦氏点压痛、反跳痛阳性',
            'auxiliary_exam': '血常规：WBC 14.5×10^9/L；B超：右下腹肠管肿胀',
            'main_diagnosis': '急性化脓性阑尾炎',
            'secondary_diagnosis': '无',
            'surgery_plan': '腹腔镜阑尾切除术',
            'anesthesia_type': '全身麻醉',
            'doctor_name': random.choice(['普外科医生C']),
            'admission_time': random_date()
        })

    # 正常乳腺良性肿瘤 + 局麻手术 (5条)
    for i in range(5):
        records.append({
            'patient_id': f'N{1000+i+1:03d}',
            'age': random.randint(25, 45),
            'gender': '女',
            'chief_complaint': '发现左乳肿块2个月',
            'present_illness': '患者2个月前无意中发现左乳外上象限一肿块，约花生米大小，无疼痛，无乳头溢液。',
            'past_history': '体健',
            'physical_exam': '左乳外上象限可及一约2cm×1.5cm肿块，边界清，活动度好，无橘皮样改变',
            'auxiliary_exam': '乳腺彩超：左乳低回声结节（BI-RADS 3类）',
            'main_diagnosis': '左乳纤维腺瘤',
            'secondary_diagnosis': '无',
            'surgery_plan': '左乳肿块切除术（局麻）',
            'anesthesia_type': '局部麻醉',
            'doctor_name': random.choice(['乳腺外科医生A']),
            'admission_time': random_date()
        })

    # 确保正好100条
    assert len(records) == 100, f'Expected 100 records, got {len(records)}'
    return records


def generate_violating_records():
    """生成30条违反约束的入院记录"""
    records = []

    # ===== 约束1：主诊断→必做检查 =====
    # V001-V002: 骨折 without X线/CT (2条)
    records.append({
        'patient_id': 'V001',
        'age': 35,
        'gender': '男',
        'chief_complaint': '外伤后右腕疼痛、活动受限1小时',
        'present_illness': '患者1小时前摔倒，右手撑地，伤后右腕疼痛、肿胀、活动受限。',
        'past_history': '体健',
        'physical_exam': '右腕肿胀，压痛阳性，可及骨擦音',
        'auxiliary_exam': '血常规、凝血功能、生化常规（均正常）',  # 无X线/CT
        'main_diagnosis': '右桡骨远端骨折',
        'secondary_diagnosis': '无',
        'surgery_plan': '手法复位+石膏外固定',
        'anesthesia_type': '无',
        'doctor_name': '李明',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V002',
        'age': 55,
        'gender': '女',
        'chief_complaint': '车祸伤后左大腿疼痛3小时',
        'present_illness': '患者3小时前遭遇车祸，左大腿疼痛、畸形、不能行走。',
        'past_history': '高血压病史',
        'physical_exam': '左大腿中段肿胀、畸形，可及骨擦感',
        'auxiliary_exam': '腹部B超（未见异常）',  # 无X线/CT
        'main_diagnosis': '左股骨干骨折',
        'secondary_diagnosis': '头皮血肿',
        'surgery_plan': '切开复位内固定术',
        'anesthesia_type': '全身麻醉',
        'doctor_name': '张建国',
        'admission_time': random_date()
    })

    # V003-V004: 肺炎 without 胸片/血常规 (2条)
    records.append({
        'patient_id': 'V003',
        'age': 40,
        'gender': '女',
        'chief_complaint': '发热、咳嗽2天',
        'present_illness': '患者2天前受凉后发热，体温37.8°C，轻微咳嗽，无明显咳痰。',
        'past_history': '体健',
        'physical_exam': '咽红，双肺呼吸音稍粗，未闻及干湿啰音',
        'auxiliary_exam': '肝肾功能正常',  # 无胸片/血常规
        'main_diagnosis': '急性支气管炎',
        'secondary_diagnosis': '上呼吸道感染',
        'surgery_plan': '门诊治疗',
        'anesthesia_type': '无',
        'doctor_name': '陈晓华',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V004',
        'age': 62,
        'gender': '男',
        'chief_complaint': '咳嗽、咳痰10天，加重伴发热3天',
        'present_illness': '患者10天前开始咳嗽咳痰，3天前加重伴发热，体温38.2°C。',
        'past_history': '吸烟史30年',
        'physical_exam': '双肺呼吸音粗，左下肺可闻及湿啰音',
        'auxiliary_exam': '心电图：窦性心律',  # 无胸片/血常规
        'main_diagnosis': '左下肺肺炎',
        'secondary_diagnosis': '慢性支气管炎急性发作',
        'surgery_plan': '抗感染治疗',
        'anesthesia_type': '无',
        'doctor_name': '赵敏',
        'admission_time': random_date()
    })

    # V005: 心梗 without 心肌酶/心电图 (1条)
    records.append({
        'patient_id': 'V005',
        'age': 58,
        'gender': '男',
        'chief_complaint': '胸闷、心前区不适5小时',
        'present_illness': '患者5小时前出现胸闷，呈压榨样，伴大汗，含服速效救心丸后略缓解。',
        'past_history': '高血压病史8年，吸烟史30年',
        'physical_exam': 'BP 140/90mmHg，神志清楚，双肺未闻及啰音',
        'auxiliary_exam': '腹部CT：肝囊肿',  # 无心肌酶/心电图
        'main_diagnosis': '急性心肌梗死？',
        'secondary_diagnosis': '高血压2级（极高危）',
        'surgery_plan': '待排',
        'anesthesia_type': '无',
        'doctor_name': '周海涛',
        'admission_time': random_date()
    })

    # ===== 约束2：性别→妇科诊断互斥 =====
    # V006-V008: 男性 with 妊娠 (3条)
    records.append({
        'patient_id': 'V006',
        'age': 30,
        'gender': '男',
        'chief_complaint': '体检发现异常3天',
        'present_illness': '患者3天前行常规体检，B超提示宫内孕？进一步检查。',
        'past_history': '体健',
        'physical_exam': '男性外观，喉结明显，声音低沉',
        'auxiliary_exam': 'B超：宫内可见孕囊，约6周大小，胎心搏动可见',
        'main_diagnosis': '早孕',
        'secondary_diagnosis': '无',
        'surgery_plan': '门诊随访',
        'anesthesia_type': '无',
        'doctor_name': '泌尿科医生A',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V007',
        'age': 28,
        'gender': '男',
        'chief_complaint': '腹痛伴阴道流血2小时',
        'present_illness': '患者2小时前无明显诱因出现下腹痛，呈阵发性，伴阴道少量流血，色暗红。',
        'past_history': '体健',
        'physical_exam': '男性外观，下腹压痛，腹部可及胎动感（异常）',
        'auxiliary_exam': 'B超：宫内孕，单活胎，胎盘低置状态；血HCG阳性',
        'main_diagnosis': '先兆流产',
        'secondary_diagnosis': '无',
        'surgery_plan': '保胎治疗',
        'anesthesia_type': '无',
        'doctor_name': '急诊医生A',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V008',
        'age': 35,
        'gender': '男',
        'chief_complaint': '要求终止妊娠',
        'present_illness': '患者因个人原因要求终止妊娠，孕50天。',
        'past_history': '体健，G2P1',
        'physical_exam': '男性外观，心肺腹无异常',
        'auxiliary_exam': 'B超：宫内孕，单胎，孕约50天，胎心正常',
        'main_diagnosis': '早孕（宫内孕50天）',
        'secondary_diagnosis': '无',
        'surgery_plan': '人工流产术',
        'anesthesia_type': '静脉全麻',
        'doctor_name': '妇科医生A',
        'admission_time': random_date()
    })

    # V009-V010: 女性 with 前列腺 (2条)
    records.append({
        'patient_id': 'V009',
        'age': 55,
        'gender': '女',
        'chief_complaint': '体检发现前列腺指标异常',
        'present_illness': '患者体检发现前列腺特异性抗原（PSA）升高，无尿频尿急。',
        'past_history': '体健，否认高血压、糖尿病',
        'physical_exam': '女性外观，乳腺发育正常，腹部无异常',
        'auxiliary_exam': 'PSA 15ng/mL（升高）；彩超：前列腺大小约40×30×25mm',
        'main_diagnosis': '前列腺癌',
        'secondary_diagnosis': '无',
        'surgery_plan': '前列腺根治术',
        'anesthesia_type': '全身麻醉',
        'doctor_name': '泌尿科医生B',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V010',
        'age': 68,
        'gender': '女',
        'chief_complaint': '排尿困难、尿频尿急3个月',
        'present_illness': '患者3个月前开始出现排尿困难，尿线细，伴尿频尿急，夜尿3-4次。',
        'past_history': '高血压病史10年',
        'physical_exam': '女性外观，外阴已婚已产式，尿道口无异常',
        'auxiliary_exam': '彩超：前列腺增生III度，残余尿80mL',
        'main_diagnosis': '前列腺增生症',
        'secondary_diagnosis': '高血压2级',
        'surgery_plan': '经尿道前列腺电切术',
        'anesthesia_type': '椎管内麻醉',
        'doctor_name': '泌尿科医生C',
        'admission_time': random_date()
    })

    # ===== 约束3：年龄→疾病谱 =====
    # V011-V012: 儿童(<14) 心梗 (2条)
    records.append({
        'patient_id': 'V011',
        'age': 8,
        'gender': '男',
        'chief_complaint': '胸痛、胸闷2小时',
        'present_illness': '患儿2小时前剧烈运动后出现胸痛，呈压榨样，伴胸闷、大汗。',
        'past_history': '体健，否认高血压、糖尿病家族史',
        'physical_exam': '神志清楚，面色苍白，双肺未闻及啰音',
        'auxiliary_exam': f'心电图：V1-V4 ST段抬高0.15mV；心肌酶：CK-MB 80U/L，肌钙蛋白I 3.5ng/mL',
        'main_diagnosis': '急性前壁心肌梗死',
        'secondary_diagnosis': '心律失常？',
        'surgery_plan': '急诊PCI术',
        'anesthesia_type': '全身麻醉',
        'doctor_name': '儿科医生C',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V012',
        'age': 12,
        'gender': '女',
        'chief_complaint': '胸闷心悸1天',
        'present_illness': '患儿1天前受惊吓后出现胸闷心悸，无发热咳嗽，无胸痛。',
        'past_history': '体健',
        'physical_exam': '神志清楚，咽红，心率100次/分，可闻及期前收缩',
        'auxiliary_exam': '心电图：多源性室性期前收缩；心肌酶：CK-MB 60U/L',
        'main_diagnosis': '急性心肌梗死',
        'secondary_diagnosis': '病毒性心肌炎待排',
        'surgery_plan': '监护下治疗',
        'anesthesia_type': '无',
        'doctor_name': '儿科医生D',
        'admission_time': random_date()
    })

    # V013-V014: 老人(>65) 先天性疾病 (2条)
    records.append({
        'patient_id': 'V013',
        'age': 72,
        'gender': '男',
        'chief_complaint': '体检发现心脏杂音',
        'present_illness': '患者体检时心脏听诊发现杂音，平素无明显不适。',
        'past_history': '高血压病史20年，冠心病病史10年',
        'physical_exam': 'BP 150/90mmHg，心尖区可闻及3/6级收缩期杂音',
        'auxiliary_exam': '心脏彩超：房间隔缺损（继发孔型），缺损口约1.5cm',
        'main_diagnosis': '先天性心脏病-房间隔缺损',
        'secondary_diagnosis': '高血压2级；冠心病',
        'surgery_plan': '房间隔缺损修补术',
        'anesthesia_type': '全身麻醉',
        'doctor_name': '心外科医生A',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V014',
        'age': 68,
        'gender': '女',
        'chief_complaint': '反复活动后气促2年',
        'present_illness': '患者2年来出现活动后气促，进行性加重，轻微活动即感胸闷气短。',
        'past_history': '高血压病史15年',
        'physical_exam': 'BP 155/95mmHg，发育正常，口唇轻度紫绀，杵状指',
        'auxiliary_exam': '心脏彩超：室间隔缺损（肌部），左室扩大',
        'main_diagnosis': '先天性心脏病-室间隔缺损',
        'secondary_diagnosis': '心力衰竭II-III级',
        'surgery_plan': '室间隔缺损修补术+心衰治疗',
        'anesthesia_type': '全身麻醉',
        'doctor_name': '心内科医生A',
        'admission_time': random_date()
    })

    # ===== 约束4：主诊断→手术匹配 =====
    # V015-V017: 骨折 without 骨科/外科手术 (3条)
    records.append({
        'patient_id': 'V015',
        'age': 45,
        'gender': '男',
        'chief_complaint': '左小腿外伤后疼痛肿胀3天',
        'present_illness': '患者3天前工作时被重物砸伤左小腿，疼痛肿胀，外院X线示左胫骨骨折。',
        'past_history': '体健',
        'physical_exam': '左小腿肿胀明显，压痛阳性，可及骨擦感',
        'auxiliary_exam': 'X线：左胫骨中段骨折，错位明显',
        'main_diagnosis': '左胫骨骨折',
        'secondary_diagnosis': '左小腿软组织挫伤',
        'surgery_plan': '骨科门诊随诊',  # 无骨科手术安排
        'anesthesia_type': '无',
        'doctor_name': '急诊医生B',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V016',
        'age': 33,
        'gender': '女',
        'chief_complaint': '右腕部摔伤后疼痛活动受限6小时',
        'present_illness': '患者6小时前摔倒，右手撑地，伤后右腕疼痛、肿胀、活动受限。',
        'past_history': '体健',
        'physical_exam': '右腕部"餐叉"畸形，压痛阳性',
        'auxiliary_exam': 'X线：右桡骨远端Colles骨折',
        'main_diagnosis': '右桡骨远端骨折',
        'secondary_diagnosis': '无',
        'surgery_plan': '药物保守治疗',  # 无骨科手术
        'anesthesia_type': '无',
        'doctor_name': '李明',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V017',
        'age': 60,
        'gender': '男',
        'chief_complaint': '摔伤后左髋疼痛不能行走1天',
        'present_illness': '患者1天前不慎摔倒，左髋部着地，伤后左髋疼痛，不能站立行走。',
        'past_history': '骨质疏松病史',
        'physical_exam': '左髋部压痛，左下肢短缩外旋畸形',
        'auxiliary_exam': 'X线：左股骨颈骨折',
        'main_diagnosis': '左股骨颈骨折',
        'secondary_diagnosis': '骨质疏松症',
        'surgery_plan': '卧床休息，口服钙剂',  # 无手术
        'anesthesia_type': '无',
        'doctor_name': '内科医生A',
        'admission_time': random_date()
    })

    # V018-V020: 眼科疾病 without 眼科手术 (3条)
    records.append({
        'patient_id': 'V018',
        'age': 70,
        'gender': '女',
        'chief_complaint': '右眼视物不清1年',
        'present_illness': '患者1年前无明显诱因出现右眼视力进行性下降，不伴眼痛。',
        'past_history': '高血压病史',
        'physical_exam': '右眼视力0.1，左眼0.6，晶体混浊++',
        'auxiliary_exam': '眼科B超：玻璃体混浊',
        'main_diagnosis': '右眼老年性白内障',
        'secondary_diagnosis': '无',
        'surgery_plan': '药物治疗（白内停滴眼液）',  # 无眼科手术
        'anesthesia_type': '无',
        'doctor_name': '眼科医生C',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V019',
        'age': 55,
        'gender': '男',
        'chief_complaint': '左眼眼压升高、胀痛3天',
        'present_illness': '患者3天前出现左眼胀痛，伴视力下降，伴有同侧头痛，恶心呕吐1次。',
        'past_history': '近视600度',
        'physical_exam': '左眼结膜混合充血，角膜雾状水肿，瞳孔散大',
        'auxiliary_exam': '眼压：左眼45mmHg（升高）',
        'main_diagnosis': '左眼急性闭角型青光眼',
        'secondary_diagnosis': '无',
        'surgery_plan': '降眼压药物治疗',  # 无眼科手术（急性青光眼需手术）
        'anesthesia_type': '无',
        'doctor_name': '眼科医生D',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V020',
        'age': 48,
        'gender': '女',
        'chief_complaint': '右眼黑影飘动、闪光感1周',
        'present_illness': '患者1周前无明显诱因出现右眼黑影飘动，伴闪光感，无视物变形。',
        'past_history': '体健',
        'physical_exam': '右眼视力0.8，玻璃体混浊+++，眼底：颞上方视网膜灰白隆起',
        'auxiliary_exam': '眼科B超：右眼玻璃体后脱离伴局部视网膜脱离？',
        'main_diagnosis': '右眼孔源性视网膜脱离',
        'secondary_diagnosis': '无',
        'surgery_plan': '保守治疗+密切观察',  # 视网膜脱离需手术
        'anesthesia_type': '无',
        'doctor_name': '眼科医生E',
        'admission_time': random_date()
    })

    # ===== 约束5：主诊断→既往史 =====
    # V021-V023: 糖尿病 without 既往史 (3条)
    records.append({
        'patient_id': 'V021',
        'age': 55,
        'gender': '男',
        'chief_complaint': '口干多饮多尿半月',
        'present_illness': '患者半月前开始无明显诱因出现口干、多饮（每日约4000mL）、多尿、体重下降5kg。',
        'past_history': '体健，否认高血压、冠心病史',  # 无糖尿病既往史
        'physical_exam': '体型消瘦，心肺腹无异常',
        'auxiliary_exam': '空腹血糖14.5mmol/L，餐后2h血糖22.3mmol/L，糖化血红蛋白10.2%',
        'main_diagnosis': '2型糖尿病',
        'secondary_diagnosis': '糖尿病酮症？',
        'surgery_plan': '内分泌科治疗',
        'anesthesia_type': '无',
        'doctor_name': '李娜',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V022',
        'age': 62,
        'gender': '女',
        'chief_complaint': '体检发现血糖升高3天',
        'present_illness': '患者3天前行常规体检发现血糖升高，无口干多饮多尿症状。',
        'past_history': '否认高血压、糖尿病家族史',  # 无糖尿病既往史（且明确否认）
        'physical_exam': '体型微胖，心肺腹无异常',
        'auxiliary_exam': '空腹血糖8.2mmol/L，糖化血红蛋白7.5%',
        'main_diagnosis': '2型糖尿病',
        'secondary_diagnosis': '血脂异常',
        'surgery_plan': '饮食控制+药物治疗',
        'anesthesia_type': '无',
        'doctor_name': '王芳',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V023',
        'age': 48,
        'gender': '男',
        'chief_complaint': '视物模糊、伤口不愈合2周',
        'present_illness': '患者2周前出现视物模糊，下肢出现一处伤口经久不愈。',
        'past_history': '体健',  # 无糖尿病既往史
        'physical_exam': '视力下降，下肢可见一约2cm溃疡面',
        'auxiliary_exam': '空腹血糖11.8mmol/L',
        'main_diagnosis': '糖尿病足',
        'secondary_diagnosis': '2型糖尿病',
        'surgery_plan': '内分泌科治疗+换药',
        'anesthesia_type': '无',
        'doctor_name': '内分泌科医生A',
        'admission_time': random_date()
    })

    # V024-V025: 高血压 without 既往史 (2条)
    records.append({
        'patient_id': 'V024',
        'age': 58,
        'gender': '女',
        'chief_complaint': '头痛头晕1周',
        'present_illness': '患者1周前无明显诱因出现头痛头晕，测血压波动在160-180/95-105mmHg。',
        'past_history': '体健，否认肝炎、结核病史',  # 无高血压既往史
        'physical_exam': 'BP 175/100mmHg，心肺腹无异常',
        'auxiliary_exam': '血压监测：最高180/105mmHg；心电图：左室高电压',
        'main_diagnosis': '原发性高血压',
        'secondary_diagnosis': '高血压性心脏病？',
        'surgery_plan': '降压药物治疗',
        'anesthesia_type': '无',
        'doctor_name': '张磊',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V025',
        'age': 65,
        'gender': '男',
        'chief_complaint': '体检发现血压升高',
        'present_illness': '患者体检时发现血压升高，无头痛头晕，无恶心呕吐。',
        'past_history': '体健，否认冠心病家族史',  # 无高血压既往史
        'physical_exam': 'BP 165/98mmHg，心肺腹无异常',
        'auxiliary_exam': '血压监测：持续性高血压；心电图：窦性心律',
        'main_diagnosis': '原发性高血压（3级-极高危）',
        'secondary_diagnosis': '颈动脉斑块',
        'surgery_plan': '降压+调脂治疗',
        'anesthesia_type': '无',
        'doctor_name': '赵军',
        'admission_time': random_date()
    })

    # ===== 约束6：手术→麻醉方式 =====
    # V026-V030: 重大手术 without 麻醉方式 (5条)
    records.append({
        'patient_id': 'V026',
        'age': 60,
        'gender': '男',
        'chief_complaint': '确诊胃癌2周',
        'present_illness': '患者2周前确诊胃癌，无梗阻出血，要求手术治疗。',
        'past_history': '高血压病史10年',
        'physical_exam': '消瘦，浅表淋巴结未及，心肺无异常',
        'auxiliary_exam': '胃镜+病理：胃窦腺癌；CT：未见远处转移',
        'main_diagnosis': '胃窦癌',
        'secondary_diagnosis': '中度贫血',
        'surgery_plan': '胃癌根治术（远端胃大部切除术）',  # 重大手术
        'anesthesia_type': '待定',  # 无麻醉方式
        'doctor_name': '普外科医生A',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V027',
        'age': 55,
        'gender': '女',
        'chief_complaint': '发现胆囊结石3年',
        'present_illness': '患者3年前体检发现胆囊结石，平时偶有右上腹不适，今要求手术。',
        'past_history': '体健',
        'physical_exam': '腹部平软，墨菲征阴性',
        'auxiliary_exam': '彩超：胆囊结石约2cm，胆囊壁不厚',
        'main_diagnosis': '胆囊结石伴慢性胆囊炎',
        'secondary_diagnosis': '无',
        'surgery_plan': '腹腔镜下胆囊切除术',  # 重大手术
        'anesthesia_type': '未填写',  # 无麻醉方式
        'doctor_name': '肝胆外科医生A',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V028',
        'age': 70,
        'gender': '男',
        'chief_complaint': '右膝关节疼痛活动受限5年',
        'present_illness': '患者5年前开始右膝关节疼痛，逐渐加重，保守治疗无效，已无法正常行走。',
        'past_history': '高血压病史',
        'physical_exam': '右膝关节肿胀，内翻畸形，屈伸活动受限',
        'auxiliary_exam': 'X线：右膝关节退行性骨关节病，关节间隙明显变窄',
        'main_diagnosis': '右膝关节骨关节炎',
        'secondary_diagnosis': '高血压2级',
        'surgery_plan': '右全膝关节置换术',  # 重大手术
        'anesthesia_type': '术中评估',  # 无明确麻醉方式
        'doctor_name': '骨科医生C',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V029',
        'age': 42,
        'gender': '女',
        'chief_complaint': '子宫肌瘤术后3年复发',
        'present_illness': '患者3年前行子宫肌瘤剔除术，复查B超提示肌瘤复发，直径约5cm。',
        'past_history': '子宫肌瘤剔除术史',
        'physical_exam': '腹部可见陈旧手术瘢痕，妇科检查：子宫不规则增大如孕3月',
        'auxiliary_exam': 'B超：子宫多发肌瘤，最大约5cm',
        'main_diagnosis': '子宫多发肌瘤',
        'secondary_diagnosis': '无',
        'surgery_plan': '腹腔镜辅助阴式全子宫切除术',  # 重大手术
        'anesthesia_type': '无',  # 无麻醉方式
        'doctor_name': '妇科医生B',
        'admission_time': random_date()
    })

    records.append({
        'patient_id': 'V030',
        'age': 42,
        'gender': '男',
        'chief_complaint': '确诊结肠癌1周',
        'present_illness': '患者1周前肠镜确诊降结肠癌，无梗阻无出血，要求手术。',
        'past_history': '体健',
        'physical_exam': '腹部无阳性体征',
        'auxiliary_exam': '肠镜+病理：降结肠腺癌；CT：未见远处转移',
        'main_diagnosis': '降结肠癌',
        'secondary_diagnosis': '无',
        'surgery_plan': '结肠癌根治术（左半结肠切除术）',  # 重大手术
        'anesthesia_type': 'TBD',  # 无麻醉方式
        'doctor_name': '普外科医生B',
        'admission_time': random_date()
    })

    assert len(records) == 30, f'Expected 30 records, got {len(records)}'
    return records


def save_to_csv(records, filepath):
    """保存记录到CSV文件"""
    fieldnames = [
        'patient_id', 'age', 'gender', 'chief_complaint', 'present_illness',
        'past_history', 'physical_exam', 'auxiliary_exam', 'main_diagnosis',
        'secondary_diagnosis', 'surgery_plan', 'anesthesia_type', 'doctor_name',
        'admission_time'
    ]

    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def main():
    # 创建 data 目录（如果不存在）
    script_dir = Path(__file__).parent
    project_dir = script_dir.parent
    data_dir = project_dir / 'data'
    data_dir.mkdir(exist_ok=True)

    # 生成数据
    normal_records = generate_normal_records()
    violating_records = generate_violating_records()

    # 合并数据（正常在前，违反在后）
    all_records = normal_records + violating_records

    # 打乱顺序（正常和违反混合）
    random.seed(42)
    random.shuffle(all_records)

    # 保存到CSV
    output_path = data_dir / 'mock_admission_records.csv'
    save_to_csv(all_records, output_path)

    print(f'已生成 {len(normal_records)} 条正常记录和 {len(violating_records)} 条违反约束记录')
    print(f'总计 {len(all_records)} 条记录')
    print(f'已保存至: {output_path}')

    # 统计违反类型的分布
    print('\n违反约束记录分布:')
    print('- V001-V002: 骨折 without X线/CT')
    print('- V003-V004: 肺炎 without 胸片/血常规')
    print('- V005: 心梗 without 心肌酶/心电图')
    print('- V006-V008: 男性 with 妊娠诊断')
    print('- V009-V010: 女性 with 前列腺诊断')
    print('- V011-V012: 儿童(<14) 心梗')
    print('- V013-V014: 老人(>65) 先天性疾病')
    print('- V015-V017: 骨折 without 骨科手术')
    print('- V018-V020: 眼科疾病 without 眼科手术')
    print('- V021-V023: 糖尿病 without 既往史')
    print('- V024-V025: 高血压 without 既往史')
    print('- V026-V030: 重大手术 without 麻醉方式')


if __name__ == '__main__':
    main()
