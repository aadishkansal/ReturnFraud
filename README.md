# E-Commerce Return Fraud Detection

## Overview
SQL-first fraud detection system analysing return patterns across 10,000 orders
from a simulated Indian D2C e-commerce platform to identify suspicious customers
and quantify refund loss exposure.

## Key Findings
- Overall return rate: 11.9% across 10,000 orders
- Fashion highest risk category: 30% return rate
- 8 HIGH risk customers flagged with fraud scores above 70
- Lucknow highest refund loss city: ₹26.4L total exposure
- "Not as described" most common fraud reason: 17.3% of all returns

## Fraud Risk Score Components
| Factor | Weight |
|---|---|
| Return rate % | 40% |
| Account age | 25% |
| Total refund claimed | 20% |
| Vague return reasons | 15% |

## SQL Concepts Used
- CTEs (Common Table Expressions)
- Window functions (RANK, SUM OVER)
- CASE statements
- Customer segmentation
- Multi-table aggregations

## Tech Stack
Python (data generation) · SQLite · SQL · Excel (openpyxl) · Power BI

## Dashboard
[View on Power BI](#) 

## Project Structure
```
data/          → generated via generate_data.py (not pushed)
notebooks/     → SQL analysis + Excel formatting notebooks  
exports/       → Excel report + individual analysis files
```