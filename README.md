# ADiLE — AI-Powered Asset Query & Reporting

An AI/NLP-powered asset intelligence prototype that allows users to query fictional asset records using natural language and receive calculated, evidence-based answers.

## Quick Start
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    pytest -v
    streamlit run app.py

Opens at: http://localhost:8501

## Features
- Natural-language asset queries (TF-IDF + cosine similarity)
- COUNT / SUM / LIST intent classification
- Entity extraction: asset, centre, status, asset ID
- Evidence display: matching Asset IDs + full rows
- Explicit unavailable response for warranty queries
- Editable dataset with validation + CSV download
- 8 automated acceptance tests

## Example Questions
- How many laptops are at the Johor centre? -> 2 (A001, A002)
- Which assets need maintenance? -> A003, A006
- Total acquisition value in Kuala Lumpur? -> RM 8,300
- Which projectors are available? -> A005
- When does warranty for A001 expire? -> Unavailable

## Technology
Python, Streamlit, Pandas, Scikit-learn (TF-IDF, cosine similarity), Pytest

No external AI API. All calculations are deterministic and derived from data/assets.csv.
