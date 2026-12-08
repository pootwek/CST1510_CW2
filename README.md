# Quake Watch

A Streamlit app built for CST1510 Coursework 2. Quake Watch collects earthquake records from the US Geological Survey (USGS), stores them in a local SQLite database and provides pages to explore and manage the data. Users can also ask an AI assistant questions about a short summary of the dataset.

**Data source:** [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/query)

**GitHub repository:** [pootwek/CST1510_CW2](https://github.com/pootwek/CST1510_CW2)

## Features

- Fetch earthquake records from the USGS API and save selected fields to a CSV file.
- Load the data into SQLite for the app to use.
- Register and log in with passwords stored as bcrypt hashes.
- Search, filter and sort earthquake records.
- View summary figures and charts on the dashboard.
- Add, edit and delete records from the Manage page.
- Ask questions about a compact summary and sample of the data on the Ask AI page.

## Data

The data comes from the USGS earthquake API. `fetch_data.py` requests events with a magnitude of at least 2.5, selects the fields used by the app and saves them to `DATA/raw.csv`. The request is limited to 500 records. Run the fetch script again when you want to refresh the CSV.

## Run the app on Windows

You need Python and an internet connection to download the earthquake data. From PowerShell, open the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch_data.py
.\.venv\Scripts\python.exe load_data.py
.\.venv\Scripts\python.exe -m streamlit run main.py
```

Streamlit prints a local address, usually `http://localhost:8501`. Open it in a browser. Use the **Register** tab to create an account, then log in and use the page menu to open Data, Dashboard, Manage or Ask AI.

The SQLite database is created locally at `DATA/app.db` when the app runs. The database and user information are excluded from Git, so each local copy keeps its own accounts and database.

## Ask AI setup

The Ask AI page uses the Groq service through the OpenAI Python library. To enable it:

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Replace `paste-your-key-here` with your private API key.
3. Save the file and restart the app.

Keep `.streamlit/secrets.toml` private. It is ignored by Git; only the example file with a placeholder value belongs in the repository. If no key is configured, the app explains how to set one up.

The AI request includes a dataset summary, statistics and a small sample of rows rather than the whole database. Check AI-generated answers before relying on them.

## Project structure

```text
CST1510_CW2/
├── app_model/       # Database, records, login/session and AI functions
├── pages/           # Data, Dashboard, Manage and Ask AI pages
├── DATA/
│   └── raw.csv      # Downloaded earthquake data used to build the database
├── .streamlit/
│   └── secrets.toml.example
├── fetch_data.py    # Downloads and cleans data from the USGS API
├── load_data.py     # Loads the CSV into SQLite
├── main.py          # Registration and login page
├── requirements.txt # Python packages used by the project
└── README.md
```

## Testing

`pytest` is listed in `requirements.txt`, but this repository does not currently include a project test suite. The automated tests required by the coursework still need to be added and run before the testing requirement is complete.

## Deployment

This repository documents how to run the app locally. A public Streamlit Community Cloud deployment is optional and is not currently provided.
