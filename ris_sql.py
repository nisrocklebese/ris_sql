import sqlite3
import random
from datetime import datetime, timedelta

conn = sqlite3.connect('ris_database.db')
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON;")

cursor.executescript("""
DROP TABLE IF EXISTS examinations;
DROP TABLE IF EXISTS patients;
DROP TABLE IF EXISTS modalities;

CREATE TABLE patients (
    patient_id INTEGER PRIMARY KEY,
    patient_code TEXT UNIQUE NOT NULL,
    age_group TEXT NOT NULL,
    sex TEXT NOT NULL
);

CREATE TABLE modalities (
    modality_id INTEGER PRIMARY KEY,
    modality_code TEXT UNIQUE NOT NULL,
    room_name TEXT NOT NULL,
    target_tat_mins INTEGER NOT NULL
);

CREATE TABLE examinations (
    accession_no TEXT PRIMARY KEY,
    patient_id INTEGER NOT NULL,
    modality_id INTEGER NOT NULL,
    exam_date TEXT NOT NULL,
    anatomical_region TEXT NOT NULL,
    turnaround_mins REAL NOT NULL,
    is_rejected INTEGER NOT NULL CHECK (is_rejected IN (0, 1)),
    reject_reason TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (modality_id) REFERENCES modalities(modality_id)
);
""")

random.seed(42)



modalities_data = [
    (1, "X-Ray", "General Radiography Room 1", 25),
    (2, "CT", "CT Scanner Suite A", 45),
    (3, "Ultrasound", "Sonography Room 2", 30),
    (4, "MRI", "MRI Unit 1.5T", 60),
]
cursor.executemany("INSERT INTO modalities VALUES (?, ?, ?, ?);", modalities_data)


patients_data = [
    (
        i,
        f"PT-{2000 + i}",
        random.choice(["18-30", "31-45", "46-60", "61+"]),
        random.choice(["F", "M"]),
    )
    for i in range(1, 251)
]
cursor.executemany("INSERT INTO patients VALUES (?, ?, ?, ?);", patients_data)


regions = ["Chest", "Extremities", "Spine", "Abdomen", "Pelvis", "Head"]
reasons = ["Positioning Error", "Patient Motion", "Exposure Error", "Artifact"]
start_date = datetime(2025, 1, 1)

exams_data = []
for i in range(1, 801):
    mod_id = random.choices([1, 2, 3, 4], weights=[0.50, 0.25, 0.15, 0.10])[0]
    rejected = 1 if random.random() < 0.11 else 0
    reason = random.choice(reasons) if rejected == 1 else None
    tat = round(random.uniform(12.0, 75.0), 1)
    exam_dt = (start_date + timedelta(hours=i * 4)).strftime("%Y-%m-%d")

    exams_data.append((
        f"ACC-{50000 + i}",
        random.randint(1, 250),
        mod_id,
        exam_dt,
        random.choice(regions),
        tat,
        rejected,
        reason,
    ))

cursor.executemany("INSERT INTO examinations VALUES (?, ?, ?, ?, ?, ?, ?, ?);", exams_data)
conn.commit()


def run_query(title, sql_query):
    print(f"\n{'='*60}\n{title}\n{'='*60}")
    cursor.execute(sql_query)
    cols = [desc[0] for desc in cursor.description]
    print(" | ".join(cols))
    print("-" * 60)
    for row in cursor.fetchall():
        print(" | ".join(str(val) for val in row))


q1 = """
SELECT 
    m.modality_code AS Modality,
    COUNT(e.accession_no) AS Total_Exams,
    SUM(e.is_rejected) AS Rejected_Exams,
    ROUND(AVG(e.is_rejected) * 100, 2) AS Reject_Rate_Pct,
    ROUND(AVG(e.turnaround_mins), 1) AS Avg_TAT_Mins
FROM examinations e
INNER JOIN modalities m ON e.modality_id = m.modality_id
GROUP BY m.modality_code
ORDER BY Total_Exams DESC;
"""


q2 = """
WITH sla_check AS (
    SELECT 
        e.accession_no,
        m.modality_code,
        e.turnaround_mins,
        m.target_tat_mins,
        CASE 
            WHEN e.turnaround_mins > m.target_tat_mins THEN 1 
            ELSE 0 
        END AS breached_sla
    FROM examinations e
    JOIN modalities m ON e.modality_id = m.modality_id
)
SELECT 
    modality_code AS Modality,
    COUNT(*) AS Total_Studies,
    SUM(breached_sla) AS SLA_Breaches,
    ROUND(AVG(breached_sla) * 100, 1) AS Breach_Rate_Pct
FROM sla_check
GROUP BY modality_code
ORDER BY Breach_Rate_Pct DESC;
"""


q3 = """
SELECT 
    p.age_group AS Age_Group,
    e.anatomical_region AS Region,
    COUNT(*) AS Exam_Count,
    SUM(e.is_rejected) AS Rejects
FROM examinations e
JOIN patients p ON e.patient_id = p.patient_id
GROUP BY p.age_group, e.anatomical_region
HAVING SUM(e.is_rejected) >= 5
ORDER BY Rejects DESC
LIMIT 6;
"""

run_query("QUERY 1: Modality Utilisation & Reject Rates (INNER JOIN)", q1)
run_query("QUERY 2: Turnaround Time SLA Compliance (CTE + CASE)", q2)
run_query("QUERY 3: High-Reject Patient Demographics (Multi-Table + HAVING)", q3)

conn.close()
print("\nDatabase 'ris_pacs_synthetic.db' created and queried successfully.")