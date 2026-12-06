# Amazon Return Service — NoSQL Implementation

## Overview

A MongoDB implementation of the Amazon Return Service relational database developed for IE 6700 — Data Management for Analytics.

The application migrates MySQL data into MongoDB using Python, validates data integrity, and verifies equivalent business query results.

## Technologies

- Python 3.12
- MySQL
- MongoDB
- PyMongo
- MySQL Connector
- MongoDB Compass

## Database Structure

| Collection | Documents |
|---|---:|
| customers | 120 |
| products | 100 |
| drivers | 25 |
| warehouses | 8 |
| return_orders | 301 |
| **Total** | **554** |

Return items, supplier information, and truck information are embedded within their associated documents.

## Features

- Automated MySQL-to-MongoDB migration
- Embedded document modeling
- MongoDB indexing
- Data integrity validation
- SQL and NoSQL query comparison
- macOS and Windows execution scripts

## Setup

### Prerequisites

- Python 3.12
- Running MySQL server with the AmazonReturnService database imported
- Running MongoDB server

Copy `.env.example` to `.env` and configure the database connection credentials.

### macOS

```bash
chmod +x run_mac.sh
./run_mac.sh
```

### Windows

```bat
run_windows.bat
```

### Manual Execution

After creating and activating a Python virtual environment:

```bash
pip install -r requirements.txt
python database.py
python migrate.py
python validate.py
python verify_queries.py
```

## Business Queries

1. Driver Pickup Schedule
2. Return Reason Analysis
3. Supplier Return Schedule
4. Warehouse Intake Analysis

MongoDB aggregation queries are provided in `queries.js` and can be executed using MongoDB Compass or mongosh after selecting the AmazonReturnService database.

## Testing Results

| Test Category | Passed |
|---|---:|
| Collection counts | 5/5 |
| Embedded documents | 3/3 |
| Return quantities | 1/1 |
| Return reason distribution | 1/1 |
| Referential integrity | 4/4 |
| Query equivalence | 4/4 |
| **Total** | **18/18** |

All four tested MongoDB business queries produced equivalent results to their MySQL counterparts.

## Project Files

| File | Description |
|---|---|
| database.py | Database connectivity |
| migrate.py | ETL migration |
| validate.py | Data integrity validation |
| verify_queries.py | Automated query comparison |
| queries.js | MongoDB aggregation queries |
| requirements.txt | Python dependencies |
| run_mac.sh | macOS execution |
| run_windows.bat | Windows execution |

## Restore Existing MongoDB Database

Alternatively, the completed MongoDB database can be restored without running the MySQL-to-MongoDB migration.

### Prerequisites

- MongoDB Community Server
- MongoDB Database Tools
- MongoDB Compass (recommended)

Place the provided `AmazonReturnService.archive.gz` backup inside the `NoSQL/` directory.

Ensure MongoDB is running on `localhost:27017` and the destination database is empty before restoring.

### macOS

```bash
chmod +x restore_mac.sh
./restore_mac.sh
```

### Windows

```bat
restore_windows.bat
```

### Manual Restoration

```bash
mongorestore --uri="mongodb://localhost:27017/" --archive=AmazonReturnService.archive.gz --gzip --stopOnError
```

After restoration:

1. Open MongoDB Compass.
2. Connect to `mongodb://localhost:27017/`.
3. Select the `AmazonReturnService` database.
4. Verify that all five collections are present.
5. Execute the queries

## Authors

- Michael Choi
- Ahmed Fayyaz Abbasi

Northeastern University — IE 6700gi