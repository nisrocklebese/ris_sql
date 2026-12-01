# RIS/PACS Relational Database & SQL Quality Analytics

# Project Overview
This project demonstrates relational database design (RDBMS) and analytical SQL querying applied to diagnostic imaging operations. Using **SQLite** and **Python**, it models a normalised three-table healthcare imaging schema (`patients`, `modalities`, and `examinations`) populated with **100% synthetic (POPIA-compliant) data**.

---

# Relational Database Schema
* **`patients`** (`patient_id` PK, `patient_code`, `age_group`, `sex`)
* **`modalities`** (`modality_id` PK, `modality_code`, `room_name`, `target_tat_mins`)
* **`examinations`** (`accession_no` PK, `patient_id` FK, `modality_id` FK, `exam_date`, `anatomical_region`, `turnaround_mins`, `is_rejected`, `reject_reason`)

---

# SQL Techniques Demonstrated
1. **Schema Design & Referential Integrity:** Primary keys, unique constraints, `CHECK` constraints, and foreign key relationships (`PRAGMA foreign_keys = ON`).
2. **Multi-Table `INNER JOIN` & Aggregations:** Summarising examination volumes, reject rates, and average turnaround times across imaging modalities.
3. **Common Table Expressions (CTEs) & Conditional Logic (`CASE WHEN`):** Evaluating operational compliance against modality-specific turnaround time (TAT) targets.
4. **Grouped Filtering (`GROUP BY` + `HAVING`):** Identifying high-reject combinations across patient age groups and anatomical regions.

---

# How to Run
```bash
python ris_sql_queries.py
```