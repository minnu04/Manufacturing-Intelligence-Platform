# Analytics Workspace Setup

This directory contains the standard structure for analytics projects.

# Manufacturing Intelligence Platform

## Project Description

The Manufacturing Intelligence Platform is a Python-based analytics workspace designed for collecting, processing, analyzing, and visualizing manufacturing data. It provides a standardized project structure that enables team members to collaborate efficiently while maintaining clean, reproducible, and well-documented data analysis workflows.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/minnu04/Manufacturing-Intelligence-Platform.git
cd Manufacturing-Intelligence-Platform
```

### 2. Create a virtual environment

**macOS/Linux**

```bash
python3 -m venv venv
```

**Windows**

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

**macOS/Linux**

```bash
source venv/bin/activate
```

**Windows (PowerShell)**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**

```cmd
venv\Scripts\activate
```

### 4. Install project dependencies

```bash
pip install -r requirements.txt
```

### 5. Verify the installation

```bash
python -c "import pandas; print(pandas.__version__)"
```

If a version number is displayed without errors, the environment has been configured successfully.

---

## Project Structure

```text
Manufacturing-Intelligence-Platform/
│
├── analytics-workspace-setup/
│   ├── data/
│   │   ├── raw/
│   │   └── processed/
│   ├── notebooks/
│   ├── scripts/
│   └── output/
│
├── requirements.txt
├── .gitignore
├── .env.example
├── README.md
└── PRD.md
```

| Directory/File               | Purpose                                                                 |
| ---------------------------- | ----------------------------------------------------------------------- |
| `analytics-workspace-setup/` | Contains the standard analytics project workspace.                      |
| `data/raw/`                  | Stores original datasets before any processing.                         |
| `data/processed/`            | Stores cleaned and transformed datasets ready for analysis.             |
| `notebooks/`                 | Contains Jupyter notebooks for exploration and experimentation.         |
| `scripts/`                   | Contains reusable Python scripts for data processing and automation.    |
| `output/`                    | Stores generated reports, charts, visualizations, and analysis results. |
| `requirements.txt`           | Lists all Python dependencies required for the project.                 |
| `.gitignore`                 | Specifies files and folders that Git should ignore.                     |
| `.env.example`               | Template showing the required environment variables.                    |
| `PRD.md`                     | Product Requirements Document for the project.                          |

---

## Notes

* This project uses environment variables for configuration.
* Copy the example environment file before running the project:

```bash
cp .env.example .env
```

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

* Open the `.env` file and replace the placeholder values with your own configuration.
* Do **not** commit the `.env` file because it may contain sensitive information.
* The `.env` file is intentionally excluded by `.gitignore`.
