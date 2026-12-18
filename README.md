# Virtual Customer AI – Product Research & Analytics Platform

A Streamlit prototype that simulates virtual customer personas, interviews, product feature ratings and customer journeys before a company launches a product.

## Features
- User ID and password login with account registration
- Passwords stored as salted PBKDF2 hashes in SQLite
- Research orchestrator workflow overview
- Dedicated feedback explorer with feature filters and rating visualisation
- Researcher observation notes saved with each experiment
- Logout control
- Delete the report copy held by the current app session (does not remove files from the computer's Downloads folder)
- Product information and experiment setup
- Synthetic customer persona generation (age, occupation, interests, budget)
- Behaviour and psychology profile simulation
- Virtual interview answers
- Product feature rating simulation
- Customer journey simulation
- Interactive analytics: feature ratings, rating distribution, behaviour segments, budget segments
- SQLite experiment, customer, feedback, interview and journey storage
- CSV customer export and PDF research report

## Run in VS Code
Open the `virtual_customer_ai` folder in VS Code. In the terminal run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## Project structure
- `app.py` – Streamlit dashboard and navigation
- `persona_engine.py` – Modules 1–9: personas, behaviour, psychology, memory, interviews, ratings, journeys and orchestration
- `database.py` – Module 12: SQLite database and experiment storage
- `reporting.py` – Module 14: PDF report generation and feature analysis
- `requirements.txt` – required Python libraries

Module 10 and 13 concepts (Pandas, NumPy, Matplotlib/Plotly, Streamlit, Faker) are used in analytics and dashboard.

## Important limitation
This is a rule-based synthetic research prototype. It generates simulated customer responses and ratings; it is not a trained AI model and does not represent real customers. Use results for early idea exploration, then validate important decisions with real users.


## First-time use
1. Run the app using the commands above.
2. Select **Create account** on the login page and create a user ID and password (at least 8 characters).
3. Log in with those details.

This is a local educational prototype. Accounts are stored in the local SQLite database and are not a production-grade hosted identity system. Experiments are currently shared within the local project database rather than isolated by account. Use synthetic/demo data only.
