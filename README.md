# Smart Life Planner
<p align="center">
  <img src="doc/banner.svg" alt="Smart Life Planner Banner" />
</p>

A full-stack **Python**, **Flask**, and **SQLite** web engineering application designed to help users plan practical trips across Pakistan and manage monthly household budgets with automated PDF financial report generation.

## Developer Information

* **Developer:** Ali Raza
* **Project Type:** Web Engineering Academic Project
* **Architecture:** Modular Flask MVC / Service-Layer Architecture with SQLite Persistence

## Project Overview

**Smart Life Planner** brings two essential everyday planning tools into one clean, unified web workspace:

1. **Pakistan Trip Planner:**
   * Evaluates travel feasibility based on the user's available budget, departure city, destination, duration (days and nights), number of travellers, and travel/accommodation/transport preferences.
   * Computes itemized cost breakdowns (Transport, Accommodation, Food, Activities & Miscellaneous, plus a 10% Emergency Allowance), per-person expenses, and remaining budget.
   * Suggests practical budget-friendly alternatives and generates day-by-day trip itineraries.

2. **Monthly Budget Manager:**
   * Tracks monthly budgets synchronized with the local machine date and time.
   * Supports category-wise planned vs. actual spending tracking, real-time remaining balance, and savings rate calculation.
   * Allows users to add, edit, and delete expense records with instant summary updates.

3. **PDF Financial Reporting:**
   * Exports structured monthly financial reports as downloadable PDF documents featuring unique Report IDs, generation timestamps, category breakdowns, savings summaries, and overspending indicators.

## Key Features

* **User Authentication & Data Isolation:** Secure login and registration ensuring each user's budgets, categories, expenses, and saved trip plans remain private in SQLite.
* **Dynamic Trip Cost Engine:** Uses structured destination datasets (`data/destinations.json`) to calculate realistic travel estimates across Pakistan.
* **System Time Compliance:** Relies on the local machine clock for monthly budget cycles, expense logging, and PDF report timestamps.
* **Interactive UI & Clean Design:** Responsive Jinja2 templates styled with modern typography, clear status badges, and intuitive forms.

## Technology Stack

* **Backend:** Python 3, Flask
* **Database:** SQLite (`instance/smart_life_planner.db`)
* **Frontend:** HTML5, CSS3, JavaScript, Jinja2 Templates
* **PDF Generation:** Python PDF Reporting Module (`pdf/`)
* **Modeling & Documentation:** SVG UML Diagrams, Markdown

## Project Structure

```text
python-smart-life-planner/
├── app.py
├── main.py
├── wsgi.py
├── requirements.txt
├── README.md
├── config/
├── data/
│   └── destinations.json
├── database/
├── doc/
│   ├── banner.svg
│   ├── use_case_diagram.svg
│   ├── trip_planner_activity.svg
│   ├── budget_manager_activity.svg
│   ├── class_diagram.svg
│   ├── er_diagram.svg
│   └── screenshots/
│       ├── homepage.png
│       ├── trip-planner.png
│       ├── trip-results.png
│       ├── budget-manager.png
│       ├── budget-results.png
│       └── reports.png
├── instance/
│   └── smart_life_planner.db
├── models/
├── pdf/
├── reports/
├── routes/
├── services/
├── static/
├── templates/
├── tests/
└── utils/
```

## Architecture & UML Diagrams

### Project Banner
![Smart Life Planner Banner](doc/banner.svg)

### Use Case Diagram
![Use Case Diagram](doc/use_case_diagram.svg)

### Activity Diagrams

#### Pakistan Trip Planner Activity
![Trip Planner Activity Diagram](doc/trip_planner_activity.svg)

#### Monthly Budget Manager Activity
![Budget Manager Activity Diagram](doc/budget_manager_activity.svg)

### Class Diagram
![Class Diagram](doc/class_diagram.svg)

### Entity-Relationship (ER) Diagram
![ER Diagram](doc/er_diagram.svg)

## Application Screenshots

### Homepage
![Homepage Screenshot](doc/screenshots/homepage.png)

### Pakistan Trip Planner Form
![Trip Planner Screenshot](doc/screenshots/trip-planner.png)

### Trip Cost Estimate & Breakdown
![Trip Results Screenshot](doc/screenshots/trip-results.png)

### Monthly Budget Manager
![Budget Manager Screenshot](doc/screenshots/budget-manager.png)

### Budget Breakdown & Recent Expenses
![Budget Results Screenshot](doc/screenshots/budget-results.png)

### Generated PDF Financial Report
![PDF Report Screenshot](doc/screenshots/reports.png)

## Local Setup & Installation

1. **Navigate to the project directory:**
   ```powershell
   cd python-smart-life-planner
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install required dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the Flask application:**
   ```powershell
   python app.py
   ```

5. **Open in your browser:**
   Navigate to `http://127.0.0.1:5000` to use the application.

## Notes & Assumptions

* The application is designed to run locally via Flask and SQLite without requiring an external cloud deployment URL.
* Destination prices and travel cost calculations are illustrative estimates created for academic demonstration and planning purposes.