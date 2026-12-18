<div align="center">

# CovidPedia

**This app enables a user to go through various Covid-19 records of different countries, edit them and also visualize them**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Demo Video](https://link-to-video) 

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

This application addresses the difficulty of accessing, interpreting and managing COVID-19 statistics.It is designed for researchers,students and members of the public who are interested in exploring COVID-19 data through visualizations, record management and AI- assisted queries.The application uses the COVID-19 data obtained from the following API endpoint:(https://disease.sh/v3/covid-19/countries).

## Features

- **Secure authentication** – support user registration and login with bcrypt password hashing and optional two-factor authentification (2FA).
- **SQLite database** – support Create, Read, Update and Delete(CRUD) operations through parameterised SQL queries.
- **Data page** – display COVID-19 records with filtering and data exploration functionality.
- **Dashboard page** – present users with statistical metrics and interactive visualisations using Streamlit, Pandas and Matplotlib.
- **AI chat assistant page** – allow users to ask COVID-19 related questions. *(Google Gemini API)*
- **Profile management** – enable a user to view and manage their account information.
- **External data integration** – retrieve country-level COVID-19 statistics from *(https://disease.sh/v3/covid-19/countries)*

## Tech Stack

| Area                |         Tools             |
|---------------------|---------------------------|
| Language            |    Python 3.14.7          |
| Web app             |      Streamlit            |
| Database            |         SQLite            |
| Security            | bcrypt, Streamlit secrets |
| Data                | Pandas, Requests          |
| AI                  | *( Google Gemini API)*.   |
| Data visualisation  |       Matplotlib          |


## Getting Started
**Prerequisites:** Python 3.14.7 and Git.

```bash
git clone https://github.com/EVE-user/CST1510_CW2
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
streamlit run main.py
```

### Configuration

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
GEMINI_API_KEY = "your-api-key-here"
```

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to explore, filter and analyse COVID-19 records.
3. Navigate to the **Dashboard** to view statistical metrics and interactive visualisations.
4. Add, edit or delete records in **Manage**.
5. Open the **Ask AI** page to ask COVID-19 related questions.
6. Visit **Profile** to view and manage your account information.

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Chat AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py              # Main CovidPedia entry point.
├── auth.py              # User authentication.
├── fetch_data.py        # Retrieves COVID-19 data from the API.
├── load_data.py         # Loads data into SQLite.
├── requirements.txt     # Project dependencies.
├── .gitignore           # Files excluded from Git
├── README.md
│
├── pages/
│   ├── 1_Data.py         # COVID-19 records and filtering.
│   ├── 2_Dashboard.py    # Data visualizations i.e.charts.
│   ├── 3_Manage.py       # Add, edit or remove a record.
│   ├── 4_Ask_AI.py       # Ask AI questions about COVID-19.
│   └── 5_Profile.py      # User profile management.
│
├── app_model/
│   ├── __init__.py           
│   ├── db.py              # Database connection.
│   ├── schema.py          # Database table definitions.
│   ├── users.py           # User registration and login.
│   ├── session.py         # Session and access control.
│   ├── records.py         # CRUD functions for records.
│   └── ai.py              # AI integration.
│
├── DATA/                 
│   ├── app.db             # SQLite database.
│   └── raw.csv            # COVID-19 dataset.
│
├── tests/                  
│   ├── test_project.py     # Project tests.
│
├── docs/
|   ├── screenshot-login.png # Login page screenshot.
│   ├── screenshot-chat.png  # Ask AI page screenshot.
│
└── .streamlit/             
    └── secrets.toml.example # Example of API configuration.
```

## Security

- Passwords are hashed using **bcrypt** with unique salts; plain-text passwords are never stored.
- All SQL queries use **parameterised queries** to prevent SQL injection attacks.
- API keys are stored in `.streamlit/secrets.toml`, which is listed in `.gitignore` and excluded from version control.
- Protected pages use `st.session_state` and authentication checks to prevent unauthorised access by logged-out users.

## Deployment (optional)

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste the contents of `secrets.toml` under *Settings → Secrets*.

**Deployment link: https://cst1510cw2-qdasnf2wwgfzrrmbxkrcnu.streamlit.app **

## Author

**Evelyn Franklin Rwezimula** · M01141886 · [GitHub](https://github.com/EVE-user/CST1510_CW2)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** *COVID-19 dataset (https://disease.sh/v3/covid-19/countries).*

- **Libraries:** 
  [requests](https://docs.python-requests.org/en/latest/index.html),
  [Streamlit](https://docs.streamlit.io/), 
  [bcrypt](https://pypi.org/project/bcrypt/), 
  [pandas](https://pandas.pydata.org/),
  [Matplotlib](https://matplotlib.org/stable/index.html),
  [PyOTP](https://pypi.org/project/pyotp/),
  [qrcode](https://pypi.org/project/qrcode/).


- **Generative AI:** *To solve various errors upon deployment such as:*
 ChatGPT (OpenAI) was used as a development support tool for debugging Python errors, troubleshooting deployment issues and generating visual assets incorporated into the application. Specific debugging assistance included resolving `NameError` and `ModuleNotFoundError` exceptions, correcting missing imports and addressing deployment dependency issues.
