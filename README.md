# Mudra Loan Default Risk Analysis

## 1. Project Overview
This project demonstrates MongoDB integration, data preparation, CRUD operations, machine-learning classification, evaluation metrics, and data visualization using a sample of Mudra loan records.

## 2. Technologies Used
- Python 3.12
- MongoDB 8.0
- PyMongo
- Pandas
- Scikit-learn
- Matplotlib
- Seaborn

## 3. Dataset
- Original file: `data/Mudra_loans.csv`
- Working sample: `data/mudra_loans_sample_1000.csv`
- Sample size: 1,000 records
- Number of columns: 26
- Target variable: `default`
  - `0`: No default
  - `1`: Default

Sample target distribution:
- No default: 718 (71.8%)
- Default: 282 (28.2%)

The first 1,000 rows are used to keep the project manageable on a local computer.

## 4. MongoDB Configuration
- Database: `mudra_loan_ca2`
- Collection: `loan_records`
- Local connection URI: `mongodb://localhost:27017/`

The project demonstrates inserting, reading, updating, and deleting a temporary test document while preserving the 1,000 imported loan records.

## 5. Setup Instructions for Ubuntu
1. Install Python 3 and MongoDB Community Server.
2. Start MongoDB with `sudo systemctl start mongod`.
3. From the project root, create a virtual environment:
   `python3 -m venv .venv`
4. Activate it:
   `source .venv/bin/activate`
5. Install dependencies:
   `pip install -r requirements.txt`

## 6. How to Run
Run commands from the project root with the virtual environment activated:

- Inspect and prepare the sample: `python src/inspect_data.py`
- Test MongoDB connectivity: `python src/mongodb_test.py`
- Import the sample: `python src/import_data.py`
- Demonstrate CRUD operations: `python src/crud_operations.py`
- Train and evaluate models: `python src/train_models.py`
- Generate charts: `python src/visualize_results.py`

**Note:** Run the import script only when the collection is empty. The script avoids importing a second copy if it detects existing documents.

## 7. Machine-Learning Method
The target is binary classification. Two models are compared:
