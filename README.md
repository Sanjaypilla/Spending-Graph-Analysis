# spending-graph-analysis
Graph-based analysis of spending behavior using transaction data
How To Run App:

python -m venv .venv

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
>> .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

python -m streamlit run app.py