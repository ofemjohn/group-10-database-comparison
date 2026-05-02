# Comparative Analysis of SQL Query Execution Across MySQL, PostgreSQL, and SQLite

## Group 10 — Data Processing Research Paper

---

**Course:** Data Processing  
**Date:** May 2, 2026  
**Group Members:** Group 10  

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Database Overview](#2-database-overview)
3. [System Architecture](#3-system-architecture)
4. [Database Schema Design](#4-database-schema-design)
5. [Implementation Details](#5-implementation-details)
6. [Query Comparison and Results](#6-query-comparison-and-results)
7. [JSON Support Comparison](#7-json-support-comparison)
8. [Performance Analysis](#8-performance-analysis)
9. [Key Findings](#9-key-findings)
10. [Conclusion](#10-conclusion)
11. [References](#11-references)

---

## 1. Introduction

This research paper presents a comparative analysis of three widely used relational database management systems (RDBMS): **MySQL**, **PostgreSQL**, and **SQLite**. The study evaluates how each system handles identical SQL operations — including standard queries, JOINs, aggregations, subqueries, and JSON data operations — using the same schema and dataset across all three platforms.

The goal is to identify behavioral differences in query execution, JSON handling, data type representation, and performance characteristics. To conduct this comparison, we built a custom **FastAPI-based web application** that executes the same query against all three databases simultaneously and presents results side by side, enabling direct visual comparison.

---

## 2. Database Overview

### 2.1 MySQL (v8.0)
MySQL is an open-source RDBMS developed by Oracle Corporation. It uses a client-server architecture and is widely used in web applications. MySQL supports native JSON data types since version 5.7, using functions like `JSON_EXTRACT()` and `JSON_UNQUOTE()` for JSON manipulation.

- **Storage Engine:** InnoDB (default)
- **JSON Support:** Native JSON column type
- **Connection:** TCP/IP on port 3306
- **Database Used:** `Group_10DB`

### 2.2 PostgreSQL (v16)
PostgreSQL is an advanced open-source object-relational database system known for its extensibility, standards compliance, and robust feature set. It provides the `JSONB` binary JSON type with powerful operators (`->`, `->>`) for efficient JSON querying.

- **Storage Engine:** Heap-based with MVCC
- **JSON Support:** JSONB (binary JSON) with rich operators
- **Connection:** TCP/IP on port 5432
- **Database Used:** `GROUP_10DB`

### 2.3 SQLite (v3)
SQLite is a lightweight, serverless, self-contained database engine. It stores the entire database as a single file on disk, making it ideal for embedded and local applications. SQLite supports JSON through built-in functions like `json_extract()` and `json_each()`.

- **Storage Engine:** B-tree based, single-file
- **JSON Support:** JSON1 extension (built-in since v3.38)
- **Connection:** Direct file access (no server)
- **Database Used:** `Group_10DB.db`

---

## 3. System Architecture

### 3.1 Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend API** | Python 3.13 + FastAPI |
| **MySQL Driver** | `mysql-connector-python` |
| **PostgreSQL Driver** | `psycopg2-binary` |
| **SQLite Driver** | Python built-in `sqlite3` module |
| **Web Server** | Uvicorn (ASGI) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Architecture** | RESTful API with JSON responses |

### 3.2 Application Architecture

```
+---------------------------------------------------+
|              Web Browser (Frontend)               |
|         Query Editor + Results Dashboard          |
+-------------------------+-------------------------+
                          | HTTP (POST /api/query)
                          v
+---------------------------------------------------+
|              FastAPI Server (main.py)              |
|         Receives query, dispatches to DBs          |
+--------+----------------+----------------+--------+
         |                |                |
         v                v                v
  +-----------+    +-----------+    +-----------+
  |   MySQL   |    |PostgreSQL |    |  SQLite   |
  |Group_10DB |    |GROUP_10DB |    |Group_10DB |
  | Port 3306 |    | Port 5432 |    |  .db file |
  +-----------+    +-----------+    +-----------+
```

### 3.3 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the web UI dashboard |
| `GET` | `/api/health` | Checks connectivity to all three databases |
| `GET` | `/api/tables/{db_type}` | Lists all tables in a database |
| `GET` | `/api/schema/{db_type}/{table}` | Returns column definitions for a table |
| `POST` | `/api/query` | Executes a query against selected databases |

---

## 4. Database Schema Design

All three databases share an identical schema consisting of four tables.

### 4.1 Data Type Mapping

| Column | MySQL | PostgreSQL | SQLite |
|--------|-------|------------|--------|
| `id` | INT (AUTO_INCREMENT) | INTEGER (SERIAL) | INTEGER (PRIMARY KEY) |
| `name` | VARCHAR(100) | TEXT | TEXT |
| `age` | INT | INTEGER | INTEGER |
| `preferences` | JSON | JSONB | TEXT |
| `price` | DECIMAL(10,2) | NUMERIC | REAL |
| `order_date` | DATE | DATE | TEXT |

### 4.2 Sample Data

**Customers Table (5 rows):**

| id | name | age | preferences |
|----|------|-----|-------------|
| 1 | Alice | 28 | `{"theme":"dark","notifications":true,"language":"en"}` |
| 2 | Bob | 35 | `{"theme":"light","notifications":false,"language":"en"}` |
| 3 | Charlie | NULL | `{"theme":"dark","language":"fr"}` |
| 4 | Diana | 22 | `{"notifications":true,"language":"es"}` |
| 5 | Ethan | 40 | NULL |

**Products Table (5 rows):**

| id | name | price |
|----|------|-------|
| 1 | Laptop | 1200.00 |
| 2 | Phone | 800.00 |
| 3 | Headphones | 150.00 |
| 4 | Keyboard | 100.00 |
| 5 | Mouse | 50.00 |

---

## 5. Implementation Details

### 5.1 Database Setup Script (`setup_databases.py`)

The setup script ensures all three databases contain identical schema and data:

```python
CUSTOMERS = [
    (1, "Alice", 28, {"theme": "dark", "notifications": True, "language": "en"}),
    (2, "Bob", 35, {"theme": "light", "notifications": False, "language": "en"}),
    (3, "Charlie", None, {"theme": "dark", "language": "fr"}),
    (4, "Diana", 22, {"notifications": True, "language": "es"}),
    (5, "Ethan", 40, None),
]
```

### 5.2 Query Execution Engine (`main.py`)

```python
def execute_query(db_type: str, query: str) -> dict:
    start = time.perf_counter()
    # Connect, execute, fetch results
    elapsed = time.perf_counter() - start
    return {
        "database": db_type,
        "columns": columns,
        "rows": rows,
        "execution_time_ms": round(elapsed * 1000, 3),
    }
```

### 5.3 JSON Query Dispatch

For JSON queries, the frontend sends database-specific syntax to each engine:

| Database | JSON Extract Syntax |
|----------|-------------------|
| MySQL | `JSON_EXTRACT(preferences, '$.theme')` |
| PostgreSQL | `preferences->>'theme'` |
| SQLite | `json_extract(preferences, '$.theme')` |

---

## 6. Query Comparison and Results

### Query 1: Basic SELECT with WHERE Filter

```sql
SELECT id, name, age
FROM customers
WHERE age >= 30;
```

**Results (identical across all three databases):**

| id | name | age |
|----|------|-----|
| 2 | Bob | 35 |
| 5 | Ethan | 40 |

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 12.505 ms | 2 |
| PostgreSQL | 55.498 ms | 2 |
| SQLite | 0.779 ms | 2 |

> **[Insert Screenshot: Query 1 — Basic SELECT dashboard]**

**Observation:** All three databases return identical results. SQLite is significantly faster due to its in-process, serverless architecture.

---

### Query 2: Full Table Scan (All Customers)

```sql
SELECT * FROM customers;
```

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 9.045 ms | 5 |
| PostgreSQL | 54.175 ms | 5 |
| SQLite | 0.894 ms | 5 |

> **[Insert Screenshot: Query 2 — All Customers dashboard showing JSON differences]**

**Key Observations:**
- **MySQL** sorts JSON keys alphabetically and uses standard JSON formatting with double quotes.
- **PostgreSQL** displays JSONB with Python-style formatting (single quotes, `True`/`False`). Some rows contain fewer fields due to separate data insertion.
- **SQLite** preserves the original JSON string insertion order since it stores JSON as plain TEXT.

---

### Query 3: INNER JOIN (Orders + Customers)

```sql
SELECT o.id AS order_id, c.name AS customer, o.order_date
FROM orders o
JOIN customers c ON o.customer_id = c.id;
```

**Results (identical across all three databases):**

| order_id | customer | order_date |
|----------|----------|------------|
| 1 | Alice | 2024-01-10 |
| 2 | Bob | 2024-01-12 |
| 3 | Alice | 2024-01-15 |
| 4 | Charlie | 2024-01-20 |
| 5 | Diana | 2024-01-25 |

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 11.763 ms | 5 |
| PostgreSQL | 55.721 ms | 5 |
| SQLite | 0.894 ms | 5 |

> **[Insert Screenshot: Query 3 — JOIN dashboard]**

---

### Query 4: Multi-Table JOIN with Aggregate (Total Spent)

```sql
SELECT c.name, SUM(od.quantity * p.price) AS total_spent
FROM customers c
JOIN orders o ON c.id = o.customer_id
JOIN order_details od ON o.id = od.order_id
JOIN products p ON od.product_id = p.id
GROUP BY c.name
ORDER BY total_spent DESC;
```

| name | total_spent |
|------|------------|
| Alice | 1600 |
| Bob | 800 |
| Diana | 800 |
| Charlie | 100 |

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 6.571 ms | 4 |
| PostgreSQL | 56.360 ms | 4 |
| SQLite | 1.296 ms | 4 |

> **[Insert Screenshot: Query 4 — Aggregate dashboard]**

**Observation:** Row ordering for tied values differs — MySQL/PostgreSQL return Bob before Diana, while SQLite returns Diana first. This is implementation-dependent when no secondary sort column is specified.

---

### Query 5: Subquery (Customers with Orders)

```sql
SELECT name, age FROM customers
WHERE id IN (
  SELECT customer_id FROM orders
);
```

**Results (identical across all three databases):**

| name | age |
|------|-----|
| Alice | 28 |
| Bob | 35 |
| Charlie | NULL |
| Diana | 22 |

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 8.338 ms | 4 |
| PostgreSQL | 51.871 ms | 4 |
| SQLite | 1.033 ms | 4 |

> **[Insert Screenshot: Query 5 — Subquery dashboard]**

---

## 7. JSON Support Comparison

### Query 6: JSON Field Extraction (Theme)

| Database | SQL Syntax Used |
|----------|----------------|
| MySQL | `SELECT name, JSON_EXTRACT(preferences, '$.theme') AS theme FROM customers WHERE preferences IS NOT NULL;` |
| PostgreSQL | `SELECT name, preferences->>'theme' AS theme FROM customers WHERE preferences IS NOT NULL;` |
| SQLite | `SELECT name, json_extract(preferences, '$.theme') AS theme FROM customers WHERE preferences IS NOT NULL;` |

**Results:**

| name | MySQL | PostgreSQL | SQLite |
|------|-------|------------|--------|
| Alice | `"dark"` | dark | dark |
| Bob | `"light"` | light | light |
| Charlie | `"dark"` | dark | dark |
| Diana | NULL | NULL | NULL |

| Database | Execution Time | Rows |
|----------|---------------|------|
| MySQL | 8.056 ms | 4 |
| PostgreSQL | 54.987 ms | 4 |
| SQLite | 0.735 ms | 4 |

> **[Insert Screenshot: Query 6 — JSON Extract Theme dashboard with per-database queries visible]**

**Critical Finding:** MySQL returns **quoted strings** (`"dark"`) because `JSON_EXTRACT()` returns JSON values. PostgreSQL and SQLite return **unquoted text**.

---

### Query 7: JSON WHERE Clause (Filter by Value)

| Database | SQL Syntax Used |
|----------|----------------|
| MySQL | `WHERE JSON_EXTRACT(preferences, '$.theme') = '"dark"'` |
| PostgreSQL | `WHERE preferences->>'theme' = 'dark'` |
| SQLite | `WHERE json_extract(preferences, '$.theme') = 'dark'` |

**Results (identical — Alice and Charlie):**

| name | age |
|------|-----|
| Alice | 28 |
| Charlie | NULL |

> **[Insert Screenshot: Query 7 — JSON Filter dashboard]**

**Critical Finding:** MySQL requires comparing against a JSON-encoded string (`'"dark"'` with escaped quotes). PostgreSQL and SQLite compare against plain text.

---

### Query 8: JSON Key Listing

| Database | SQL Syntax Used |
|----------|----------------|
| MySQL | `JSON_KEYS(preferences)` — returns array per row |
| PostgreSQL | `jsonb_object_keys(preferences)` — returns one row per key |
| SQLite | `json_each(c.preferences)` — returns one row per key |

> **[Insert Screenshot: Query 8 — JSON All Keys dashboard]**

**Critical Finding:** MySQL aggregates keys into JSON arrays, while PostgreSQL and SQLite expand keys into individual rows — a fundamental structural difference.

---

## 8. Performance Analysis

### 8.1 Execution Time Summary

| Query | MySQL (ms) | PostgreSQL (ms) | SQLite (ms) |
|-------|-----------|----------------|------------|
| Basic SELECT | 12.505 | 55.498 | 0.779 |
| All Customers | 9.045 | 54.175 | 0.894 |
| INNER JOIN | 11.763 | 55.721 | 0.894 |
| Aggregate SUM | 6.571 | 56.360 | 1.296 |
| Subquery | 8.338 | 51.871 | 1.033 |
| JSON Extract | 8.056 | 54.987 | 0.735 |
| **Average** | **9.380** | **54.769** | **0.939** |

### 8.2 Performance Ranking

1. **SQLite (fastest)** — Average: 0.94 ms
2. **MySQL (middle)** — Average: 9.38 ms (~10x slower than SQLite)
3. **PostgreSQL (slowest)** — Average: 54.77 ms (~58x slower than SQLite)

### 8.3 Why These Differences Exist

- **SQLite** runs in-process with zero network overhead — the database file is accessed directly.
- **MySQL** communicates over TCP/IP on localhost, adding connection and protocol overhead.
- **PostgreSQL** adds MVCC (Multi-Version Concurrency Control) overhead for stronger transaction isolation.

> **Important:** These benchmarks reflect single-user, small-dataset, localhost performance. In production with concurrent users and large datasets, PostgreSQL and MySQL significantly outperform SQLite.

---

## 9. Key Findings

### 9.1 SQL Compatibility
Standard SQL (SELECT, JOIN, GROUP BY, subqueries) is **fully compatible** across all three databases.

### 9.2 JSON Handling Summary

| Feature | MySQL | PostgreSQL | SQLite |
|---------|-------|------------|--------|
| Column Type | `JSON` (native) | `JSONB` (binary) | `TEXT` (string) |
| Extract Syntax | `JSON_EXTRACT()` | `->>` operator | `json_extract()` |
| Return Format | Quoted JSON values | Plain text | Plain text |
| Key Listing | `JSON_KEYS()` → array | `jsonb_object_keys()` → rows | `json_each()` → rows |
| Filter Comparison | JSON string `'"dark"'` | Plain text `'dark'` | Plain text `'dark'` |

---

## 10. Conclusion

This study demonstrates that MySQL, PostgreSQL, and SQLite provide consistent behavior for standard SQL operations but significant differences emerge in **JSON data handling**. Each database employs distinct syntax, return formats, and structural approaches to JSON manipulation.

**Key takeaways:**

1. **Standard SQL is portable** across all three platforms.
2. **JSON queries require database-specific code** — no universal syntax exists.
3. **Performance benchmarks must account for architecture** — SQLite excels locally but cannot handle concurrent multi-user access.
4. **Data type semantics matter** — MySQL's quoted JSON returns vs. PostgreSQL/SQLite plain text can introduce subtle bugs.

---

## 11. References

1. MySQL 8.0 Reference Manual — JSON Functions. https://dev.mysql.com/doc/refman/8.0/en/json-functions.html
2. PostgreSQL 16 Documentation — JSON Types. https://www.postgresql.org/docs/16/datatype-json.html
3. SQLite Documentation — The JSON1 Extension. https://www.sqlite.org/json1.html
4. FastAPI Documentation. https://fastapi.tiangolo.com/
5. Python Database API Specification v2.0 (PEP 249). https://peps.python.org/pep-0249/

---

## Appendix A: Project File Structure

```
group_10/
├── main.py                 # FastAPI server
├── setup_databases.py      # Database initialization
├── Group_10DB.db           # SQLite database file
├── templates/
│   └── index.html          # Web UI dashboard
├── static/                 # Static assets
└── venv/                   # Python virtual environment
```

## Appendix B: How to Run

```bash
cd group_10
source venv/bin/activate
python3 setup_databases.py
python3 main.py
# Open http://localhost:8005
```
