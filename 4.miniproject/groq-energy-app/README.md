# Energy Usage Analyzer (Streamlit + pandas + Groq)

## Run (Windows PowerShell)
    cd groq-energy-app
    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Groq API key
Create a key at https://console.groq.com/keys, then either paste it in the
app sidebar, or copy `.env.example` to `.env` and put the key there.
Never share or commit your key. Charts and tables work without a key.

## Files
- app.py: Streamlit screen
- data.py: validation and calculations (pandas)
- ai.py: Groq request
- energy_usage.csv: sample data
