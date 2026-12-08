# CST1510 Coursework 2

This app loads earthquake records from the US Geological Survey API, stores them
in SQLite and provides pages to view, chart and manage the data. Logged-in users
can also ask an AI assistant questions about a short summary of the dataset.

## Run the app

From the project folder, install the listed packages and prepare the data:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch_data.py
.\.venv\Scripts\python.exe load_data.py
.\.venv\Scripts\python.exe -m streamlit run main.py
```

Use the Register tab to create a login, then open Data, Dashboard, Manage or Ask
AI from the page menu.

## Ask AI setup

The AI page needs a Groq API key. Copy
`.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and replace the
example value with your key. Keep `secrets.toml` private; it is ignored by Git.

The AI receives a short summary and a small sample of the earthquake table, not
the complete database. Check the response before relying on it.

## Main files

- `fetch_data.py` gets earthquake data from the USGS API.
- `load_data.py` loads the CSV into SQLite.
- `main.py` and `pages/` provide login, data, dashboard, management and AI pages.
- `app_model/` contains the database, user, record and AI functions.
- `DATA/app.db` and `.streamlit/secrets.toml` stay local and are excluded from Git.
