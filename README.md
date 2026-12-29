# Pre-Surgical Decision Support

An AI-assisted web application for pre-surgical assessment and decision support. The system helps organize patient information, generate predictions using a trained machine learning model, and present results through a simple dashboard and reporting interface.

> **Disclaimer:** This project is intended for educational and demonstration purposes only. Its predictions are decision-support outputs and must be reviewed by qualified medical professionals. It should not be used as a replacement for clinical judgment or patient-care decisions.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [How the System Works](#how-the-system-works)
- [Privacy and Security](#privacy-and-security)
- [Future Enhancements](#future-enhancements)
- [Author](#author)

## Overview

Pre-Surgical Decision Support is designed to make pre-surgical information easier to record, review, and analyze. Patient details are entered through the web interface, processed by the application, and used by the trained prediction model (`prediction_model.pkl`) together with its feature scaler (`scaler.pkl`). The result is displayed to the user and can be reviewed through the records and reports sections.

The project demonstrates the integration of:

- A Python web application
- HTML/CSS/JavaScript user interface
- A trained machine learning model
- Patient records and report management
- Local database storage

## Features

- **Patient Management:** Enter and manage pre-surgical patient information.
- **Prediction System:** Generate a model-based prediction from the submitted patient details.
- **Dashboard:** View the main application dashboard and related information.
- **Records Management:** Access previously entered patient records.
- **Reports:** View generated patient/ prediction reports.
- **Archive:** Access archived records through the archive section.
- **User Interface:** Responsive web pages for login, patient entry, prediction, results, and settings.
- **Static Assets:** Separate CSS and JavaScript files for styling and client-side behaviour.

## Technologies Used

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Machine Learning | Pickle-based trained model (`prediction_model.pkl`, `scaler.pkl`) |
| Database | SQLite (`database.db`, stored locally and excluded from GitHub) |
| Tools | Git, GitHub, VS Code-compatible project structure |

## Project Structure

```text
Pre-Surgical Assist AI/
├── app.py
├── requirements.txt
├── prediction_model.pkl
├── scaler.pkl
├── IMPLEMENTATION_PLAN.md
├── Main.java
├── run.sh
├── static/
│   ├── css/
│   │   ├── archive.css
│   │   ├── dashboard.css
│   │   ├── login.css
│   │   ├── patient.css
│   │   ├── records.css
│   │   ├── report.css
│   │   ├── settings.css
│   │   └── style.css
│   └── js/
│       ├── dashboard.js
│       ├── main.js
│       ├── patient.js
│       └── validation.js
└── templates/
    ├── archive.html
    ├── dashboard.html
    ├── footer.html
    ├── index.html
    ├── login.html
    ├── navbar.html
    ├── patient.html
    ├── prediction.html
    ├── records.html
    ├── report.html
    ├── result.html
    ├── settings.html
    └── sidebar.html
```

> Local-only folders/files such as `.venv`, `.venv-1`, credentials, the database, uploads, and generated reports are intentionally excluded from the Git repository.

## Prerequisites

Before running the project, install:

- [Python 3.x](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/gayatri084/Pre-Surgical-Decision-Support.git
cd Pre-Surgical-Decision-Support
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## How to Run

After activating the virtual environment and installing the dependencies, run:

```bash
python app.py
```

Then open the local URL displayed in the terminal in your browser. It will usually be:

```text
http://127.0.0.1:5000/
```

## How the System Works

1. Open the application in a web browser.
2. Navigate to the patient section and enter the required patient/pre-surgical details.
3. Submit the details for prediction.
4. The patient data is prepared and scaled using `scaler.pkl`.
5. The trained model in `prediction_model.pkl` generates the prediction.
6. View the result, check patient records, and open the related report from the application interface.

## Privacy and Security

This repository is configured to exclude sensitive local files through `.gitignore`, including:

```text
credentials.txt
.env
database.db
uploads/*
reports/*
.venv/
.venv-1/
__MACOSX/
*.log
```

Please follow these practices when working on the project:

- Never commit passwords, API keys, tokens, or credential files.
- Do not upload real patient-identifiable data to a public repository.
- Use dummy/sample data for testing and demonstrations.
- Keep the local database and generated reports out of Git.

## Future Enhancements

Possible improvements for future versions include:

- Stronger authentication and role-based access control
- Database migration and automated sample-data setup
- Model-performance evaluation and documented accuracy metrics
- Prediction explanation for each result
- Automated tests for the application and model pipeline
- PDF report export
- Deployment to a cloud hosting platform
- Improved accessibility and mobile responsiveness

## Author

**Gayatri**

GitHub: [@gayatri084](https://github.com/gayatri084)

Repository: [Pre-Surgical-Decision-Support](https://github.com/gayatri084/Pre-Surgical-Decision-Support)
