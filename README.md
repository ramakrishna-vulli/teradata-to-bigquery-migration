# Teradata to BigQuery Migration Simulator

A Python and PySpark-based migration simulator demonstrating a practical **Teradata-to-BigQuery migration workflow** using synthetic data.

The project focuses on source-to-target metadata mapping, data-type conversion, PySpark-based transformation, migration validation, reconciliation, and automated testing.

---

## Project Overview

This project simulates a simplified enterprise data migration from **Teradata** to **Google BigQuery**.

Instead of connecting to a production Teradata or BigQuery environment, the project uses synthetic CSV data to represent the source system and generates BigQuery-compatible target data locally.

The migration workflow includes:

1. Source-to-target metadata configuration
2. Teradata-to-BigQuery data-type mapping
3. Type mapping validation
4. PySpark-based data transformation
5. Column renaming
6. Data-type conversion
7. Target data generation
8. Source-to-target reconciliation
9. Duplicate detection
10. Business-value reconciliation
11. Automated PyTest validation

---

## Architecture

```text
                    SYNTHETIC TERADATA
                         SOURCE
                           |
             +-------------+-------------+
             |                           |
             v                           v
       CUSTOMER.csv               TRANSACTION.csv
             |                           |
             +-------------+-------------+
                           |
                           v
                Migration Configuration
                           |
                           v
                Type Mapping Engine
                           |
                    10/10 PASS
                           |
                           v
                       PySpark
                           |
             +-------------+-------------+
             |                           |
             v                           v
       Customer Transform       Transaction Transform
             |                           |
             +-------------+-------------+
                           |
                           v
                BigQuery-Compatible
                     Target Model
                           |
                           v
                  Reconciliation Engine
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
      Row Counts       Primary IDs      Duplicates
          |                |                |
          +----------------+----------------+
                           |
                           v
                 Business Validation
                           |
                           v
                  Migration Status
```

---

## Technology Stack

| Technology | Version / Usage                  |
| ---------- | -------------------------------- |
| Python     | 3.12                             |
| PySpark    | 4.2.0                            |
| PyTest     | 9.1.1                            |
| Py4J       | 0.10.9.9                         |
| Java       | 17                               |
| Git        | Version control                  |
| GitHub     | Source repository                |
| CSV        | Synthetic source/target data     |
| JSON       | Migration metadata configuration |

---

## Project Structure

```text
teradata-to-bigquery-migration/
│
├── config/
│   └── migration_config.json
│
├── data/
│   ├── customer_source.csv
│   ├── customer_target.csv
│   ├── transaction_source.csv
│   └── transaction_target.csv
│
├── sql/
│
├── src/
│   ├── __init__.py
│   ├── metadata_mapper.py
│   ├── migrate_data.py
│   ├── pipeline.py
│   ├── reconcile.py
│   └── type_mapper.py
│
├── tests/
│   ├── test_migration.py
│   ├── test_reconciliation.py
│   └── test_type_mapper.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

# Migration Workflow

## 1. Migration Configuration

The migration metadata is stored in:

```text
config/migration_config.json
```

The configuration defines:

* Source platform
* Target platform
* Source database
* Target dataset
* Source table
* Target table
* Source column
* Source data type
* Target column
* Target data type

Example:

```json
{
  "source_name": "ACCOUNT_BALANCE",
  "source_type": "DECIMAL(18,2)",
  "target_name": "account_balance",
  "target_type": "NUMERIC"
}
```

This allows the migration logic to be driven by metadata instead of hardcoding every mapping.

---

# Teradata to BigQuery Data-Type Mapping

The project supports the following mappings:

| Teradata  | BigQuery  |
| --------- | --------- |
| BYTEINT   | INT64     |
| SMALLINT  | INT64     |
| INTEGER   | INT64     |
| BIGINT    | INT64     |
| FLOAT     | FLOAT64   |
| REAL      | FLOAT64   |
| DECIMAL   | NUMERIC   |
| NUMBER    | NUMERIC   |
| CHAR      | STRING    |
| VARCHAR   | STRING    |
| CLOB      | STRING    |
| DATE      | DATE      |
| TIMESTAMP | TIMESTAMP |
| TIME      | TIME      |

### Examples

```text
VARCHAR(100)
        ↓
STRING
```

```text
DECIMAL(18,2)
        ↓
NUMERIC
```

```text
TIMESTAMP(6)
        ↓
TIMESTAMP
```

The type-mapping engine removes precision and length specifications before validating the base data type.

---

# Source Data

Synthetic source data is used to represent Teradata tables.

## CUSTOMER

```text
CUSTOMER_ID
CUSTOMER_NAME
EMAIL
ACCOUNT_BALANCE
CREATED_DATE
```

Example:

```text
1001,Ravi Kumar,ravi.kumar@example.com,25000.50,2026-01-15
```

## TRANSACTION

```text
TRANSACTION_ID
CUSTOMER_ID
TRANSACTION_AMOUNT
TRANSACTION_DATE
TRANSACTION_TS
```

Example:

```text
50001,1001,2500.00,2026-07-01,2026-07-01 09:15:00
```

The source data is completely synthetic and intended only for demonstration and portfolio purposes.

---

# PySpark Migration Transformation

The migration transformation is implemented using PySpark.

The source CSV files are loaded into Spark DataFrames.

### Customer transformation

The transformation performs:

* Column renaming
* Integer-to-long conversion
* Decimal conversion
* Date conversion
* Target column naming

Example:

```text
CUSTOMER_ID
      ↓
customer_id

ACCOUNT_BALANCE
      ↓
account_balance

CREATED_DATE
      ↓
created_date
```

### Transaction transformation

The transformation performs:

* Transaction ID conversion
* Customer ID conversion
* Decimal conversion
* Date conversion
* Timestamp conversion
* Target column renaming

Example:

```text
TRANSACTION_ID
      ↓
transaction_id

TRANSACTION_AMOUNT
      ↓
transaction_amount

TRANSACTION_TS
      ↓
transaction_ts
```

---

# BigQuery-Compatible Target Model

The transformed data represents the structure expected by the BigQuery target.

## Customer Target

```text
customer_id       INT64
customer_name     STRING
email             STRING
account_balance   NUMERIC
created_date      DATE
```

## Transaction Target

```text
transaction_id       INT64
customer_id          INT64
transaction_amount   NUMERIC
transaction_date     DATE
transaction_ts       TIMESTAMP
```

The current implementation writes the target data locally as CSV to simulate the BigQuery target layer.

---

# Reconciliation Framework

Data reconciliation is one of the key components of the project.

The reconciliation engine validates whether the migrated data is consistent with the source data.

The following checks are implemented.

## 1. Row Count Validation

Source and target row counts are compared.

Example:

```text
Customer:
5 → 5 [PASS]

Transaction:
10 → 10 [PASS]
```

---

## 2. Customer ID Validation

Source customer IDs are compared with target customer IDs.

The validation detects:

* Missing customer IDs
* Unexpected customer IDs

Result:

```text
Customer IDs: [PASS]
```

---

## 3. Transaction ID Validation

Source transaction IDs are compared with target transaction IDs.

Result:

```text
Transaction IDs: [PASS]
```

---

## 4. Duplicate Detection

The migration checks for duplicate:

* Customer IDs
* Transaction IDs

Current result:

```text
Customer duplicates: 0 [PASS]

Transaction duplicates: 0 [PASS]
```

---

## 5. Transaction Amount Reconciliation

The total transaction amount is calculated independently on source and target data.

Current result:

```text
Source total: 25,502.00
Target total: 25,502.00
Difference:       0.00
Status:           PASS
```

This provides a basic business-level reconciliation in addition to row-level validation.

---

# End-to-End Pipeline

The complete migration workflow can be executed using:

```bash
python src/pipeline.py
```

The pipeline performs three stages.

### Stage 1 — Type Mapping

```text
[1/3] Validating type mappings...
Type mappings: 10/10 passed
```

### Stage 2 — PySpark Migration

```text
[2/3] Migrating source data...
Customers migrated: 5
Transactions migrated: 10
```

### Stage 3 — Reconciliation

```text
[3/3] Running reconciliation...

Customer validation:
Row count: 5 -> 5 [PASS]
Customer IDs: [PASS]
Customer duplicates: 0 [PASS]

Transaction validation:
Row count: 10 -> 10 [PASS]
Transaction IDs: [PASS]
Transaction duplicates: 0 [PASS]
Transaction amount: 25502.00 -> 25502.00 [PASS]

Reconciliation checks: 7 passed, 0 failed
```

Final result:

```text
MIGRATION COMPLETED SUCCESSFULLY
All migration validation checks passed.
```

---

# Automated Testing

The project includes automated tests using PyTest.

## Test Categories

### Type Mapping Tests

Tests include:

* VARCHAR normalization
* DECIMAL normalization
* TIMESTAMP normalization
* INTEGER mapping
* DECIMAL mapping
* VARCHAR mapping
* DATE mapping
* TIMESTAMP mapping
* Valid mapping detection
* Invalid mapping detection

### Migration Tests

Tests include:

* Customer transformation
* Transaction transformation
* Column names
* Row counts
* Data values
* Numeric conversions

### Reconciliation Tests

Tests include:

* Row count PASS
* Row count FAIL
* Customer ID PASS
* Customer ID FAIL
* Transaction ID PASS
* Transaction amount PASS

---

# Test Results

Current automated test result:

```text
18 passed
0 failed
```

The test suite can be executed using:

```bash
python -m pytest tests -v
```

Expected result:

```text
18 passed
```

---

# Installation

## Prerequisites

The project requires:

* Python 3.12
* Java 17
* Git

PySpark 4.2.0 is used for Spark processing.

---

## 1. Clone the Repository

```bash
git clone https://github.com/ramakrishna-vulli/teradata-to-bigquery-migration.git
```

Navigate to the project:

```bash
cd teradata-to-bigquery-migration
```

---

## 2. Create a Virtual Environment

Windows:

```bash
python -m venv .venv
```

Activate:

```bash
.venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

---

# Running the Migration

Run the complete migration:

```bash
python src/pipeline.py
```

The pipeline will:

```text
Validate metadata
      ↓
Run PySpark transformation
      ↓
Generate target data
      ↓
Run reconciliation
      ↓
Return migration status
```

---

# Running Tests

Run all tests:

```bash
python -m pytest tests -v
```

Run only type-mapping tests:

```bash
python -m pytest tests/test_type_mapper.py -v
```

Run migration tests:

```bash
python -m pytest tests/test_migration.py -v
```

Run reconciliation tests:

```bash
python -m pytest tests/test_reconciliation.py -v
```

---

# Windows Environment Note

This project was developed and tested on Windows.

Spark may display warnings related to:

```text
winutils.exe
HADOOP_HOME
hadoop.home.dir
NativeCodeLoader
```

The current implementation uses PySpark for the transformation layer while using Python's local CSV handling for the final simulated target output.

This allows the migration transformation and reconciliation workflow to run successfully on the local Windows development environment without requiring a production Hadoop installation.

---

# Design Principles

The project follows several data-engineering principles:

### Metadata-driven migration

Migration mappings are stored in JSON rather than being scattered throughout the transformation code.

### Separation of concerns

Different responsibilities are separated into individual modules:

```text
type_mapper.py
    ↓
Type mapping

metadata_mapper.py
    ↓
Metadata validation

migrate_data.py
    ↓
PySpark transformation

reconcile.py
    ↓
Migration validation

pipeline.py
    ↓
End-to-end orchestration
```

### Automated validation

Migration correctness is validated through both:

* Automated unit tests
* Source-to-target reconciliation

### Synthetic data

All data is synthetic and safe for public portfolio use.

---

# Future Enhancements

The project can be extended with additional migration capabilities.

## Planned Enhancements

* Direct Teradata metadata extraction
* Teradata SQL parsing
* Teradata SQL-to-BigQuery SQL conversion
* Direct BigQuery integration
* Google Cloud Storage integration
* BigQuery table creation
* Schema comparison automation
* Partitioning recommendations
* BigQuery clustering recommendations
* Large-volume PySpark processing
* Incremental migration support
* Migration audit logging
* Detailed reconciliation reports
* CSV/HTML migration dashboards
* GitHub Actions CI/CD
* Cloud-based execution using GCP

---

# Portfolio Objective

This project demonstrates practical concepts relevant to a Data Engineering migration project:

```text
Teradata
   ↓
Metadata Mapping
   ↓
Python
   ↓
PySpark
   ↓
Data Transformation
   ↓
BigQuery-Compatible Model
   ↓
Data Validation
   ↓
Reconciliation
   ↓
Automated Testing
```

The project is intended to demonstrate migration engineering concepts using a fully synthetic dataset and local development environment.

---

# Author

**Ramakrishna Vulli**

Data Engineering | Python | PySpark | SQL | Teradata | GCP | BigQuery

GitHub:

https://github.com/ramakrishna-vulli

---

## License

This project is provided for educational, demonstration, and portfolio purposes.
