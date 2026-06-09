# Loan Expert System

A hybrid application that evaluates loan applications using a Prolog-based expert system and presents the analysis through a clean, modern Python Tkinter graphical interface.

## Overview

The **Loan Expert System** is designed to automatically assess a customer's financial profile and determine their eligibility for a loan. It analyzes multiple factors such as age, income, credit score, employment status, existing debt, and the purpose of the loan. Based on these factors, the system calculates the Debt-to-Income (DTI) ratio, monthly repayments, and assigns a credit risk classification to provide a comprehensive loan decision.

The project consists of two main components:
1. **Prolog Expert System (`loan_risk_expert_system.pl`)**: The core logic engine that contains customer facts, financial calculation rules, risk classification rules, and decision logic.
2. **Python Tkinter GUI (`Untitled.py`)**: A user-friendly desktop application that acts as a frontend. It allows users to select a customer and view their detailed financial profile and the final loan decision in an intuitive layout.

## Features

- **Automated Loan Decisions**: Provides decisions such as "Strong Approval", "Conditional Approval", "Cautious Approval", or "Rejected" along with specific reasoning.
- **Financial Calculations**: Automatically computes Debt-to-Income (DTI) ratio and estimated monthly repayments.
- **Risk Assessment**: Classifies credit risk (low, medium, high, very high) based on credit scores and loan purpose risk.
- **Modern GUI**: A single-window Tkinter interface with a sidebar for customer selection and a main panel for viewing results.
- **Prolog Integration**: Uses a subprocess bridge to query SWI-Prolog directly from Python.

## Prerequisites

To run this application, you need to have the following installed on your system:

- **Python 3.8 or higher**: Required for the Tkinter GUI. No additional external Python packages are needed (only standard libraries are used).
- **SWI-Prolog**: The Prolog engine used to execute the expert system rules.
  - Download and install from [SWI-Prolog Official Website](https://www.swi-prolog.org/download/stable).
  - Ensure that `swipl` is available in your system's PATH, or installed in the default Windows directory (`C:\Program Files\swipl\bin\swipl.exe`).

## How to Run

1. Clone or download this repository to your local machine.
2. Ensure both `loan_risk_expert_system.pl` and the Python script (`Untitled.py`) are in the same directory.
3. Open a terminal or command prompt in the project directory.
4. Run the Python GUI script:
   ```bash
   python Untitled.py
   ```
5. The graphical interface will open. Select a customer from the sidebar to view their loan risk analysis and decision.

## Project Structure

- `loan_risk_expert_system.pl`: The Prolog source code containing the facts, rules, and logic for the expert system.
- `Untitled.py`: The Python script containing the Tkinter GUI and the bridge code to interface with SWI-Prolog. *(Note: Consider renaming this file to `loan_interface.py` for better clarity)*.
