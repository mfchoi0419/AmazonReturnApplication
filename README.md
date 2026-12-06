# Amazon Online Return Service

**IE 6700 — Data Management for Analytics**

**Group 3**

## 1. Overview

A Python-based analytics application that connects to a MySQL database and performs descriptive analytics on product returns, warehouse intake, and customer return activity using an interactive Streamlit dashboard.

## 2. Prerequisites

- Python 3.12
- MySQL Server
- MySQL Workbench (recommended)
- Internet connection for initial dependency installation

## 3. Database Setup

1. Open MySQL Workbench.
2. Connect to your MySQL server.
3. Import the provided AmazonReturnService.sql file.
4. Verify that the AmazonReturnService schema contains eight tables.
5. Ensure your MySQL account has permission to read the database.

## 4. Running the Application

### macOS

Double-click run_mac.command.

Alternatively, execute the following commands in Terminal from the project directory:

```
chmod +x run_mac.command
./run_mac.command
```

### Windows

Double-click run_windows.bat.

Both scripts automatically create a virtual environment, install the required Python libraries, and launch the application.

### Manual Installation

If the automatic launcher does not work, execute the following commands.

macOS:

```
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows:

```
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## 5. Database Connection

The application will open automatically in a web browser at http://localhost:8501.

Enter your MySQL connection information in the Database Configuration sidebar:

- Host / IP Address
- Port
- Username
- Password
- Database Name

Click Connect to Database.

Alternatively, copy .env.example to .env and configure your local database credentials. Select the saved password option when connecting.

## 6. Application Features

- Configurable MySQL connection
- Three embedded SQL queries
- Return reason distribution analysis
- Warehouse intake analysis
- Customer return order analysis
- Interactive charts and data tables
- Descriptive statistics
- Database connection error handling

## 7. Project Files

| File | Description |
|---|---|
| app.py | Streamlit dashboard |
| database.py | MySQL connection and query execution |
| queries.py | Embedded SQL queries |
| analytics.py | Descriptive analytics |
| requirements.txt | Python dependencies |
| .env.example | Database configuration template |
| run_mac.command | macOS launcher |
| run_windows.bat | Windows launcher |
| AmazonReturnService.sql | Database schema and records |

## 8. Security

Database credentials are configured locally and are not included in the distributed application. Users should not share their .env files. A read-only MySQL account is recommended.

## 9. Compatibility

The application and macOS launcher have been tested on macOS using Python 3.12. The Windows launcher is provided for cross-platform compatibility but has not yet been independently verified on Windows.

## NoSQL Implementation

The project also includes a MongoDB implementation of the Amazon Return Service database.

The NoSQL implementation provides:

- Automated MySQL-to-MongoDB ETL migration
- Five MongoDB collections containing 554 documents
- Embedded document modeling and indexing
- Four MongoDB aggregation queries
- 18 successful automated validation and query verification tests
- macOS and Windows execution support

See the [NoSQL Implementation](./NoSQL/README.md) for setup instructions and additional documentation.
