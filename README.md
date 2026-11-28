# Smart Life Planner — Web Application

**Project:** `python-smart-life-planner`  
**Developer:** Ali Raza · 03238763183  
**Python:** 3.10+  
**Web stack:** Flask, HTML, CSS, JavaScript, SQLite, ReportLab, pytest

Smart Life Planner is a responsive, browser-based application with two modules:

1. **Pakistan Trip Planner** — estimates a trip budget, evaluates feasibility, recalculates alternatives, and creates a day-wise outline.
2. **Monthly Budget Manager** — lets registered users set monthly budgets, plan categories, record actual expenses, track savings, and generate financial PDFs.

The website is public to visit. Personal budget and expense records are restricted to the signed-in account. The public trip calculator does not require registration; saving a trip does.

> Destination costs and preference multipliers are illustrative estimates only—not live travel prices, vendor quotes, or booking guarantees. Check current prices and travel conditions before making bookings.

## Main features

### Website
- Responsive landing page, navigation, destination explorer, About page, trip form, and budget workspace.
- CSS-based destination art; the project does not depend on image CDNs.
- Public trip calculator and account-protected personal finance pages.
- Registration and sign-in with Werkzeug password hashing.
- CSRF token protection on form and AJAX mutation requests.
- Session cookies configured HttpOnly and SameSite=Lax; HTTPS-secure cookies can be enabled with `SMART_LIFE_HTTPS=1`.

### Pakistan Trip Planner
- Budget, travellers, destination, destination type, departure city, days, nights, travel/accommodation category, and preferences.
- Nine sample destinations: Murree, Nathiagali, Swat, Kalam, Hunza, Skardu, Naran, Lahore, Islamabad.
- Cost breakdown: transport, accommodation, food, activities/miscellaneous, emergency allowance, total, cost/person, and budget difference.
- `Within Budget`, `Exactly Within Budget`, and `Over Budget` classification.
- Dynamically recalculated alternatives: minimum budget increase, reduced travellers, reduced duration/nights, destination changes, category changes, and transport/accommodation preference changes. Only recalculated alternatives within the current budget are shown as affordable options (the budget-increase option explicitly displays the required new budget).
- Alternatives are sorted by traveller count, days retained, leftover budget, and cost.
- Day-wise itinerary for exact selected days; zero-night trips supported.
- Signed-in users can save and reload trip plans. Changes are calculated in the form and only saved after the explicit Save action; loading/editing a saved plan does not overwrite it.
- PDF generation requires a confirmation step.

### Trip calculation assumptions
- Transportation estimate/person is multiplied by traveller count, travel-category factor, and transport-preference factor.
- Required rooms are `ceil(travellers / room_capacity)`.
- Accommodation is room estimate × required rooms × nights × category factor × accommodation-preference factor. No accommodation preference sets lodging to zero; zero nights always means zero lodging.
- Food estimate/person/day × travellers × days.
- Activities and miscellaneous are an estimate per traveller for the entire trip (not per day).
- Emergency allowance is 10% of subtotal.
- Total = subtotal + emergency allowance.
- Per-person = total / travellers.
- Remaining budget = budget − total; negative means shortage.

Preference multipliers (transparent estimate modifiers, not supplier prices):
- Transport: Any 1.00; Public transport 0.80; Private car 1.25; Rental 1.40.
- Accommodation: Any/Hotel 1.00; Guest house 0.85; Camping 0.40; No accommodation 0.00.
- Travel categories and accommodation categories are separately stored in `data/destinations.json`.

### Monthly Budget Manager
- Monthly setup with `Home & Kitchen` or `Personal Finance` category sets.
- Custom categories; edit planned amount/name; remove categories only when they have no expense records.
- Record, update, and delete expenses. Expense IDs are UUID-based.
- Category planned vs actual comparison, progress bars, overspending, planned/actual totals, remaining balance, savings and savings percentage, unallocated planned funds.
- Month selection, SQLite persistence, and PDF financial report.
- Personal budget data is scoped to the logged-in user in the web routes.

### PDF reports
- Trip report and Monthly Financial Report.
- ReportLab, PKR formatting, generation date, unique report ID, unique filenames, multi-page documents, and page footer with developer name/contact and page number.
- PDF endpoint checks explicit confirmation; PDFs are returned as downloads, not exposed as public links.

## Architecture

```text
Browser (HTML/CSS/JS)
       |
       v
Flask app + routes (app.py, routes/)
       |
       +-- Trip estimate service (services/web_trip_service.py)
       +-- Budget service (services/web_budget_service.py)
       +-- PDF service (pdf/pdf_generator.py)
       +-- SQLite persistence (database/db.py)
       |
       +-- templates/       Jinja pages
       +-- static/          CSS and JavaScript
       +-- data/            destination estimates
       +-- instance/        SQLite file (ignored by Git)
```

The project retains the original CLI entrypoint (`main.py`) and legacy model/service files for learning and compatibility, but the website (`app.py`) is the primary application.

## Project layout

```text
python-smart-life-planner/
├── app.py                  Flask factory and local entrypoint
├── wsgi.py                 PythonAnywhere WSGI entrypoint
├── main.py                 retained CLI entrypoint
├── config/developer.json
├── database/db.py           SQLite schema and connection helper
├── models/                  retained OOP model files
├── routes/                  Flask route blueprints
├── services/                 trip and budget services
├── utils/                    retained validation/data utilities
├── pdf/pdf_generator.py      ReportLab generation
├── templates/                 Jinja website pages
├── static/css/                 responsive styles
├── static/js/                  form/API interactions
├── data/destinations.json
├── reports/                    generated PDFs (not public static files)
├── instance/                   local SQLite database directory
└── tests/                       pytest suite
```


## Python concepts used

- **OOP retained from the CLI module:** `Destination`, `Expense`, `TripPlan`, `Budget`, `TripCalculator`, `FeasibilityChecker`, `TripOptimizer`, `TripPlanner`, `MonthlyBudgetManager`, and `ReportGenerator` separate responsibilities.
- **Collections:** `Counter` tracks category/destination counts; `defaultdict` accumulates category totals; `deque` supports itinerary/scheduling work in the retained CLI logic.
- **Web concepts:** Flask route blueprints, GET/POST/PUT/DELETE, form handling, Jinja templating, session authentication, password hashing, CSRF protection, JSON APIs, SQLite relational tables and foreign keys.
- **Validation:** numeric, finite amount, whole-number, date/month, nights-versus-days, budget month, category ownership and expense ownership validation.
- **Testing:** pytest parametrization, fixtures, `tmp_path`, temporary SQLite databases, and PDF file checks.

## Example trip estimate response (illustrative only)

A submitted trip returns a structured result similar to:

```text
Destination: Murree
Travellers: 4 | Days: 3 | Nights: 2
Transport estimate: PKR 18,000
Accommodation estimate: PKR 16,000 (2 rooms × 2 nights)
Food estimate: PKR 21,600
Activities/misc estimate: PKR 7,200
Emergency allowance (10%): PKR 7,880
Total estimate: PKR 86,680
Budget: PKR 100,000
Status: Within Budget
Remaining: PKR 13,320
```

Numbers in this example are calculated from sample database estimates and are not live market quotes.

## Install locally

Python 3.10 or newer is required.

```bash
# Windows PowerShell or CMD (run inside the project folder)
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in a browser.

On Linux/macOS, activate with `source .venv/bin/activate`.

### Run tests

```bash
pytest -v
pytest -q
```

Tests use `tmp_path` and a temporary SQLite database to avoid modifying the real database. Latest local result: **40 passed, 1 skipped**. The web-route test module requires Flask; Flask could not be installed in this build environment because network access was unavailable, so that integration module was skipped. The Flask dependency is included in `requirements.txt` and must be installed on PythonAnywhere before launching the web app.

## PythonAnywhere deployment (upload + configure once)

The included `wsgi.py` is designed for PythonAnywhere. The deployment is not a one-click ZIP publish: PythonAnywhere requires one-time web-app and WSGI configuration.

1. Download/extract the ZIP on your computer.
2. On PythonAnywhere, open **Files** and upload the project ZIP into your home directory (or upload the folder's files).
3. Open a PythonAnywhere **Bash console** and unzip the project into your home directory, so the path is `/home/YOUR_USERNAME/python-smart-life-planner`.
4. In the Bash console run:

   ```bash
   cd ~/python-smart-life-planner
   python3.10 -m venv ~/.virtualenvs/smart-life-planner
   ~/.virtualenvs/smart-life-planner/bin/pip install -r requirements.txt
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Copy the printed secret for the next step. If your PythonAnywhere account uses a different supported Python version, choose that version when creating the web app and use its interpreter command.
5. Open PythonAnywhere **Web** tab → **Add a new web app** → choose your domain → choose **Manual configuration** (Python version matching your virtual environment). Do not choose a different framework template.
6. Set **Source code** to `/home/YOUR_USERNAME/python-smart-life-planner` and virtualenv path to `/home/YOUR_USERNAME/.virtualenvs/smart-life-planner`.
7. Open the WSGI configuration file shown in the Web tab and replace its contents with:

   ```python
   import os, sys
   project = "/home/YOUR_USERNAME/python-smart-life-planner"
   if project not in sys.path:
       sys.path.insert(0, project)
   os.environ["SMART_LIFE_SECRET_KEY"] = "PASTE_THE_RANDOM_SECRET_HERE"
   os.environ["SMART_LIFE_HTTPS"] = "1"
   from app import app as application
   ```

   Replace `YOUR_USERNAME` and paste the generated secret. Keep this secret private and do not commit it to Git.
8. In the Web tab, configure static files if desired: URL `/static/` → directory `/home/YOUR_USERNAME/python-smart-life-planner/static/`. The project templates also reference Flask static URLs.
9. Click **Reload** in the Web tab. Visit your PythonAnywhere URL and test registration, login, trip calculation, budget creation, expense recording, and PDF downloads.
10. If an error appears, open the Web tab's error log. Ensure the virtualenv path and WSGI project path match exactly.

### PythonAnywhere data and maintenance
- The SQLite file is in `instance/smart_life_planner.db`; back it up periodically.
- Reports are stored under `reports/` for generated-file management, but are returned as download responses rather than publicly served.
- For backups, copy the database file before code updates.
- Do not upload or share your database file: it contains registered accounts and personal budget records.

## Developer information

- **Developer:** Ali Raza
- **Contact:** 03238763183
- Config file: `config/developer.json`

## Important production limitations

This is a web-first development release suitable for learning, review, and initial hosting. Before wider production use, add or review email verification/password-reset, stronger account recovery, rate limiting and abuse controls, privacy policy/terms, security logging, backup/restore automation, automated deployment tests on the hosting environment, and a deployment-specific secret management process. Verify the hosting provider's current plan limits and database/backups policies. This code is not a financial institution or travel booking service.
