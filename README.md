# ADiLE — AI-Powered Asset Query & Reporting

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/React + FastAPI-Frontend-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="React + FastAPI"/>
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/Pandas-Data_Processing-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"/>
  <img src="https://img.shields.io/badge/Scikit--learn-NLP-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn"/>
  <img src="https://img.shields.io/badge/Groq-AI_Integration-F55036?style=for-the-badge" alt="Groq"/>
  <img src="https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest"/>
</p>

<p align="center">
  <strong>Natural Language Asset Queries · Intelligent Data Retrieval · Verified AI Answers</strong>
</p>

<p align="center">
  <a href="https://github.com/Atef123Ahabab/ADiLE">GitHub Repository</a>
  &nbsp;·&nbsp;
  <a href="https://spectrum-dollhouse-uproar.ngrok-free.dev/">Live Application</a>
</p>

---

## 📌 Table of Contents

1. [Project Overview](#-project-overview)
2. [Key Features](#-key-features)
3. [Technology Stack](#-technology-stack)
4. [System Architecture](#-system-architecture)
5. [Project Structure](#-project-structure)
6. [Dataset Schema](#-dataset-schema)
7. [Getting Started](#-getting-started)
8. [Environment Configuration](#-environment-configuration)
9. [Four-Layer AI Architecture](#-four-layer-ai-architecture)
10. [Supported Queries](#-supported-queries)
11. [Evidence and RAG Verification](#-evidence-and-rag-verification)
12. [FastAPI Documentation](#-fastapi-documentation)
13. [React + FastAPI Frontend](#-streamlit-frontend)
14. [CSV Upload and Dataset Management](#-csv-upload-and-dataset-management)
15. [Automated Testing](#-automated-testing)
16. [Demo Guide](#-demo-guide)
17. [Security](#-security)
18. [Deployment](#-deployment)
19. [Limitations](#-limitations)
20. [Future Improvements](#-future-improvements)
21. [Learning Outcomes](#-learning-outcomes)
22. [Author](#-author)

---

## 📖 Project Overview

**ADiLE (AI-Powered Asset Query & Reporting)** is an AI-assisted asset information retrieval and reporting prototype. It enables users to interact with asset records through natural-language questions instead of manually searching spreadsheets or database tables.

The application combines Natural Language Processing (NLP), deterministic data processing, Retrieval-Augmented Generation (RAG), and answer verification to provide useful, evidence-based responses.

Users can ask questions such as:

- How many laptops are available at the Johor centre?
- Which assets require maintenance?
- What is the total acquisition value in Kuala Lumpur?
- Which projectors are currently available?
- What equipment is under maintenance?

ADiLE interprets the question, identifies relevant records, calculates results using the dataset, and can generate a contextual natural-language explanation using an LLM.

### Core Principle

> AI helps interpret and explain information, but the underlying dataset and deterministic calculations remain the source of truth.

### Project Objectives

- Make asset information accessible through natural-language queries.
- Reduce manual spreadsheet searching.
- Provide deterministic and reproducible calculations.
- Use RAG to generate contextual explanations.
- Verify generated answers against actual asset records.
- Support CSV-based dataset updates.
- Provide a user-friendly interface and REST API.
- Maintain query functionality when external AI services are unavailable.

---

## ✨ Key Features

### 1. Natural Language Processing

- English-language query interpretation.
- Text normalization and preprocessing.
- TF-IDF vectorization.
- Cosine similarity-based intent classification.
- Rule-based entity extraction.
- Asset category, centre, status, and ID recognition.
- Unknown and unsupported query handling.

### 2. AI-Powered Query Interpretation

- Optional Groq API integration.
- Structured JSON interpretation of unsupported query phrasing.
- Context-aware query processing.
- Graceful fallback when an AI provider is unavailable.
- Deterministic calculations independent of AI-generated numerical claims.

### 3. Retrieval-Augmented Generation

- Relevant asset record retrieval.
- TF-IDF-based similarity matching.
- Top-k retrieval configuration.
- Deterministic calculation context.
- Evidence-based response synthesis.
- Asset ID validation.
- Numerical result verification.

### 4. Evidence-Based Reporting

- Natural-language answers.
- Deterministic calculations.
- Supporting asset records.
- Asset ID references.
- AI availability and verification status.
- NLP interpretation and extracted filters.
- Clear handling of unsupported questions.

### 5. Asset Management

- Paginated asset retrieval.
- Asset record updates.
- CSV dataset upload.
- CSV download.
- Required-column validation.
- Unique Asset ID validation.
- Numeric and non-negative value validation.
- Atomic CSV replacement to reduce the risk of incomplete updates.

### 6. Automated Testing

The project includes a documented test suite of **28 tests**, covering NLP functionality and RAG/API behavior.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Backend logic |
| FastAPI | REST API |
| React 19 + Vite | Frontend UI |
| Tailwind CSS v4 | Styling |
| Google Gemini (`gemini-3.5-flash-lite`) | AI answer generation (RAG) |
| Scikit-learn | TF-IDF intent classification |
| Pytest | Automated testing (28 tests) |


## 🏗️ System Architecture

ADiLE follows a layered architecture that separates query interpretation, data retrieval, deterministic processing, AI-generated explanations, and answer verification.

```mermaid
flowchart TD
    A[User Question] --> B[React + FastAPI Interface]
    B --> C[Query Processing]

    C --> D[Layer 1: TF-IDF and Rules]
    D --> E{Intent Recognized?}

    E -->|Yes| F[Entity Extraction]
    E -->|No| G[Layer 2: Optional Groq Fallback]

    G --> F

    F --> H[Asset Dataset Retrieval]
    H --> I[Pandas Processing]

    I --> J[Deterministic Result]
    H --> K[Layer 3: RAG Retrieval]

    J --> K
    K --> L[Groq LLM Generation]

    L --> M[Layer 4: Answer Verification]

    M --> N{Verification Passed?}

    N -->|Yes| O[Verified AI Answer]
    N -->|No| P[Discard AI Answer]

    J --> Q[Final Response]
    O --> Q
    P --> Q

    Q --> R[Display Answer and Evidence]
```

### Architecture Principles

- The dataset is the source of truth.
- Numerical calculations are performed deterministically.
- AI-generated answers are not automatically trusted.
- Retrieved records provide supporting evidence.
- Generated answers must pass verification.
- Missing AI credentials should not disable deterministic query functionality.

---

## 📂 Project Structure

The following structure represents the documented application organization. Check the repository for the exact current filenames before making structural changes.

```text
ADiLE/
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── services.py
│   └── storage.py
│
├── src/
│   ├── __init__.py
│   ├── nlp_engine.py
│   ├── rag_engine.py
│   └── llm_provider.py
│
├── data/
│   └── assets.csv
│
├── tests/
│   ├── __init__.py
│   ├── test_nlp_engine.py
│   └── test_rag_api.py
│
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Main Components

| Component | Responsibility |
|---|---|
| `app.py` | Main React + FastAPI application |
| `src/nlp_engine.py` | NLP interpretation, intent classification, and entity extraction |
| `src/rag_engine.py` | Retrieval, AI synthesis, and answer verification |
| `src/llm_provider.py` | Groq API integration |
| `api/main.py` | FastAPI endpoints |
| `api/schemas.py` | Request and response validation |
| `api/services.py` | Asset service operations |
| `api/storage.py` | CSV storage and validation |
| `data/assets.csv` | Sample asset dataset |
| `tests/test_nlp_engine.py` | NLP tests |
| `tests/test_rag_api.py` | RAG and API tests |

---

## 📊 Dataset Schema

ADiLE uses a CSV dataset containing asset information.

**Dataset location:** `data/assets.csv`

### Dataset Fields

| Column | Description |
|---|---|
| `Asset ID` | Unique asset identifier |
| `Asset` | Asset category or equipment type |
| `Centre` | Asset location |
| `Status` | Current asset status |
| `Value (RM)` | Acquisition value in Malaysian Ringgit |

### Sample Dataset

| Asset ID | Asset | Centre | Status | Value (RM) |
|---|---|---|---|---:|
| A001 | Laptop | Johor | Available | 3,000 |
| A002 | Laptop | Johor | In use | 3,500 |
| A003 | Projector | Johor | Maintenance | 2,200 |
| A004 | Laptop | Kuala Lumpur | Available | 4,000 |
| A005 | Projector | Kuala Lumpur | Available | 2,500 |
| A006 | Printer | Kuala Lumpur | Maintenance | 1,800 |
| A007 | Projector | Selangor | In use | 2,400 |
| A008 | Scanner | Selangor | Available | 1,200 |

All records above are synthetic demonstration data.

---

## 🚀 Getting Started

### Prerequisites

Install the following software:

- Python 3.10 or newer.
- pip.
- Git.
- A code editor such as Visual Studio Code.
- A Groq API key for AI-powered features (optional).

### 1. Clone the Repository

```bash
git clone https://github.com/Atef123Ahabab/ADiLE.git

cd ADiLE
```

### 2. Create a Python Virtual Environment

macOS / Linux:

```bash
python3 -m venv venv

source venv/bin/activate
```

Windows:

```bash
python -m venv venv

venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure the Groq API Key

AI functionality is optional. To enable it, configure your Groq API key.

macOS / Linux:

```bash
export GROQ_API_KEY="YOUR_GROQ_API_KEY"
```

For React + FastAPI Community Cloud, configure the key through the application's secrets settings.

Example `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Never commit real API credentials to GitHub.

### 5. Run Automated Tests

```bash
pytest -v
```

### 6. Start the React + FastAPI Application

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

### 7. Start the FastAPI Backend (Optional)

If you want to run the REST API separately:

```bash
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

---

## 🔐 Environment Configuration

ADiLE uses environment variables to configure AI integration, dataset storage, and API upload limits.

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq API authentication |
| `ADILE_DATA_FILE` | Custom asset dataset path |
| `ADILE_MAX_UPLOAD_MB` | Maximum API CSV upload size |

### Example Configuration

```bash
export GROQ_API_KEY="YOUR_GROQ_API_KEY"

export ADILE_DATA_FILE="data/assets.csv"

export ADILE_MAX_UPLOAD_MB=25
```

For local development, you can use a `.env` file if your application is configured to load it.

Example:

```env
GROQ_API_KEY=YOUR_GROQ_API_KEY
ADILE_DATA_FILE=data/assets.csv
ADILE_MAX_UPLOAD_MB=25
```

Make sure `.env` and other secret files are excluded from version control.

---

## 🧠 Four-Layer AI Architecture

ADiLE uses four logical layers to combine traditional NLP, optional LLM interpretation, RAG, and answer verification.

| Layer | Component | Responsibility |
|---|---|---|
| 1 | TF-IDF + Rules | Intent classification and entity extraction |
| 2 | Optional Groq Fallback | Interpretation of unsupported query phrasing |
| 3 | RAG + Groq | Evidence-based answer synthesis |
| 4 | Verification | Asset ID and numerical result validation |

### Layer 1 — TF-IDF and Rule-Based NLP

**File:** `src/nlp_engine.py`

The first layer interprets natural-language questions using:

- Text preprocessing.
- TF-IDF vectorization.
- Cosine similarity.
- Intent classification.
- Rule-based entity extraction.
- Filter normalization.

Supported intents include:

```text
count
sum
list
unknown
```

### Layer 2 — Optional Groq Fallback

**Files:**

- `src/nlp_engine.py`
- `src/llm_provider.py`

The optional Groq provider helps interpret questions when the primary NLP classifier cannot confidently identify the intent.

It returns structured interpretation information, such as:

- Intent.
- Asset category.
- Centre.
- Status.
- Other applicable filters.

The LLM does not replace deterministic calculations.

### Layer 3 — RAG Synthesis

**File:** `src/rag_engine.py`

The RAG engine retrieves relevant asset records and combines them with deterministic results to generate a contextual explanation.

The generation process uses:

1. The original user question.
2. Retrieved asset records.
3. Relevant filters.
4. Deterministic calculations.
5. Instructions restricting unsupported claims.

The configured Groq model is:

```text
openai/gpt-oss-120b
```

### Layer 4 — Hallucination Verification

Before displaying an AI-generated answer, ADiLE checks its consistency with the available evidence.

Verification includes:

1. Extracting Asset IDs from the generated response.
2. Checking referenced IDs against the retrieved records.
3. Extracting monetary values.
4. Comparing numerical claims with deterministic results.
5. Rejecting answers that fail verification.

If verification fails, the generated answer is discarded and the deterministic result remains available.

### Graceful Degradation

If the Groq API key is missing or the provider is unavailable:

- The deterministic NLP engine remains available.
- Supported queries can still be processed.
- Numerical calculations continue to work.
- AI-generated explanations are skipped.

---

## 🔎 Supported Queries

ADiLE supports several natural-language query types.

### Query Types

| Intent | Example |
|---|---|
| Count | How many laptops are in Johor? |
| Sum | What is the total asset value in Kuala Lumpur? |
| List | Show all available projectors. |

### Supported Entities

| Entity | Example Values |
|---|---|
| Asset | Laptop, Projector, Printer, Scanner |
| Centre | Johor, Kuala Lumpur, Selangor |
| Status | Available, In use, Maintenance |
| Asset ID | A001, A002, A003 |

### Example Query Results

| Question | Expected Result |
|---|---|
| How many laptops are in Johor? | 2 |
| Which assets require maintenance? | A003, A006 |
| What is the total value in Kuala Lumpur? | RM 8,300 |
| Which projectors are available? | A005 |

### Unsupported Queries

For example:

```text
When does the warranty for A001 expire?
```

The sample dataset does not contain warranty information, so the system should not invent an expiration date.

### Unknown Queries

For example:

```text
What is the weather forecast tomorrow?
```

This question is outside the asset dataset's scope and should be handled as an unsupported or unknown query.

---

## 🔍 Evidence and RAG Verification

One of ADiLE's most important features is its focus on evidence-based answers.

### Example: Total Acquisition Value in Kuala Lumpur

**User question:**

```text
What is the total acquisition value in Kuala Lumpur?
```

**Retrieved records:**

| Asset ID | Asset | Centre | Value (RM) |
|---|---|---|---:|
| A004 | Laptop | Kuala Lumpur | 4,000 |
| A005 | Projector | Kuala Lumpur | 2,500 |
| A006 | Printer | Kuala Lumpur | 1,800 |

**Deterministic calculation:**

```text
RM 4,000 + RM 2,500 + RM 1,800 = RM 8,300
```

**Expected result:**

```text
Total acquisition value: RM 8,300.00
```

### Verification Rules

| Verification Rule | Expected Behavior |
|---|---|
| Asset ID validation | Referenced IDs must belong to retrieved evidence |
| Amount validation | Monetary claims must match deterministic results |
| Invalid AI answer | Generated answer is rejected |
| Missing API key | Deterministic processing remains available |
| Empty retrieval | No unsupported evidence-based answer is generated |

### RAG Response Fields

The RAG API can return fields such as:

```json
{
  "rag_available": true,
  "rag_verified": true,
  "rag_source": "groq",
  "rag_answer": "The total acquisition value in Kuala Lumpur is RM 8,300.00.",
  "rag_reason": null,
  "retrieved": [],
  "deterministic": {}
}
```

This is an illustrative response structure. Actual values and fields depend on the backend implementation.

---

## 📡 FastAPI Documentation

ADiLE provides REST API endpoints for querying, managing, and retrieving asset information.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ask` | Deterministic NLP query with optional LLM interpretation |
| POST | `/rag-ask` | RAG query with answer verification |
| GET | `/assets` | Paginated asset retrieval |
| PUT | `/assets` | Update asset records |
| POST | `/upload-csv` | Upload and validate a CSV dataset |
| GET | `/health` | Backend health information |

### Interactive API Documentation

Start the backend and visit:

```text
http://localhost:8000/docs
```

FastAPI automatically provides interactive Swagger documentation.

### Pagination

The asset retrieval endpoint supports pagination.

| Setting | Value |
|---|---:|
| Default page size | 50 |
| Maximum page size | 500 |

Example:

```text
GET /assets?page=1&page_size=50
```

---

## 🎨 React + FastAPI Frontend

ADiLE uses React + FastAPI to provide an interactive interface for asset queries and data management.

### Main Interface Capabilities

- Natural-language query input.
- AI-generated answer display when available.
- Deterministic answer display.
- Supporting asset records.
- NLP interpretation and debugging information.
- CSV upload interface.
- Asset dataset viewing.
- CSV download.
- Error and unsupported-query handling.

### Run the Frontend

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

---

## 📤 CSV Upload and Dataset Management

ADiLE supports updating asset information through CSV files.

### Required CSV Format

```csv
Asset ID,Asset,Centre,Status,Value (RM)
A001,Laptop,Johor,Available,3000
A002,Laptop,Johor,In use,3500
```

### Validation Rules

The CSV upload process validates:

- Required columns.
- Unique Asset IDs.
- Valid numerical values.
- Non-negative asset values.
- Valid CSV structure.

### Upload Workflow

1. Open the asset management interface.
2. Select the CSV upload option.
3. Choose a CSV file.
4. The application validates the dataset.
5. Valid data is saved.
6. The dataset cache is refreshed.
7. The application reruns with the updated records.

### Upload Size

The React + FastAPI uploader limit is configured in `.streamlit/config.toml`.

The FastAPI upload limit is configurable through:

```bash
ADILE_MAX_UPLOAD_MB=25
```

The actual configured limit may differ between environments.

### Download Dataset

The FastAPI backend supports dataset downloading through its configured CSV download endpoint, where available.

---

## 🧪 Automated Testing

The documented project test suite contains **28 tests**.

### Test Files

| File | Test Count | Coverage |
|---|---:|---|
| `tests/test_nlp_engine.py` | 10 | NLP classification, filters, and query behavior |
| `tests/test_rag_api.py` | 18 | API behavior, RAG verification, uploads, and pagination |
| **Total** | **28** | |

### Run Tests

```bash
pytest -v
```

Or:

```bash
pytest -q
```

### Testing Objectives

The test suite is designed to check:

- Natural-language intent classification.
- Entity extraction.
- Deterministic query processing.
- API response behavior.
- RAG answer verification.
- Rejection of unsupported Asset IDs.
- Rejection of incorrect numerical claims.
- CSV upload validation.
- Pagination behavior.
- AI-disabled fallback behavior.

LLM interactions can be mocked so that automated tests do not require live API credentials.

---

## 🎬 Demo Guide

Try the following queries after starting the application.

### 1. Count Assets

```text
How many laptops are at the Johor centre?
```

Expected result:

```text
2 laptops
```

Matching records:

```text
A001
A002
```

### 2. List Maintenance Assets

```text
Which assets need maintenance?
```

Expected matching records:

```text
A003
A006
```

### 3. Calculate Asset Value

```text
What is the total acquisition value in Kuala Lumpur?
```

Expected calculation:

```text
RM 4,000 + RM 2,500 + RM 1,800 = RM 8,300
```

Expected result:

```text
RM 8,300.00
```

### 4. Test AI Answer Generation

Submit a supported query while Groq is configured.

The application should attempt to generate a contextual explanation based on retrieved records and deterministic results.

### 5. Test Unsupported Questions

```text
When does the warranty for A001 expire?
```

The system should avoid generating unsupported warranty information.

### 6. Test Unknown Questions

```text
What is the weather forecast tomorrow?
```

The system should identify that the question is outside the asset dataset's scope.

### 7. Test Asset Management

- Open the asset management interface.
- View the asset records.
- Upload a valid CSV file.
- Confirm that the dataset updates.
- Download the dataset.

---

## 🔐 Security

Security is important when handling asset records and API credentials.

### Protect API Keys

Never commit the following files:

```text
.env
.env.*
.streamlit/secrets.toml
```

### Recommended `.gitignore`

```gitignore
# Python
venv/
__pycache__/
*.pyc
.pytest_cache/

# Environment variables and secrets
.env
.env.*
.streamlit/secrets.toml

# React + FastAPI
.streamlit/secrets.toml

# Editor files
.vscode/
.idea/

# Operating system
.DS_Store
```

### Security Best Practices

- Store API keys in environment variables or a secrets manager.
- Never expose API credentials in frontend code.
- Validate uploaded CSV files before saving.
- Enforce upload size limits.
- Restrict CORS to trusted frontend origins when deploying the API.
- Avoid exposing sensitive server error details.
- Use HTTPS in production.
- Implement authentication and role-based access control before using real organizational data.
- Back up important datasets.
- Avoid storing confidential asset information in public repositories.

---

## 🌐 Deployment

ADiLE includes a React + FastAPI application and a FastAPI backend.

### React + FastAPI Deployment

The application can be deployed using React + FastAPI Community Cloud.

Live application:

https://spectrum-dollhouse-uproar.ngrok-free.dev/

General deployment workflow:

1. Push the project to GitHub.
2. Connect the repository to React + FastAPI Community Cloud.
3. Select `app.py` as the application entry point.
4. Configure the `GROQ_API_KEY` through application secrets.
5. Deploy the application.

### FastAPI Backend Deployment

Suggested hosting platforms:

- Render.
- Railway.
- Fly.io.

Example start command:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

Configure the required environment variables in the hosting provider's dashboard.

### Production Considerations

Before production deployment:

- Configure secure API credentials.
- Use persistent storage for important asset data.
- Enable HTTPS.
- Add authentication and authorization.
- Configure backups and monitoring.
- Restrict API access where appropriate.

**Important:** React + FastAPI Community Cloud uses an ephemeral filesystem. Changes to locally stored CSV files may not survive application restarts or redeployments. A persistent database or external storage solution is recommended for production use.

---

## ⚠️ Limitations

| Limitation | Explanation |
|---|---|
| Small sample dataset | The demonstration dataset contains eight synthetic records |
| English-language focus | Entity mappings primarily target English queries |
| CSV-based storage | No full database-backed persistence |
| No authentication | No complete user identity or access-control system |
| Limited entity vocabulary | Supported categories, centres, and statuses are predefined |
| No warranty information | Warranty-related questions cannot be answered from the sample data |
| External AI dependency | AI-generated explanations require an available LLM provider |
| Prototype scope | Not designed as a complete enterprise asset-management platform |

---

## 🔮 Future Improvements

### NLP and AI

- Semantic embeddings.
- Improved intent classification.
- Multilingual query support.
- Better ambiguity detection.
- Streaming AI responses.
- Expanded RAG evaluation.

### Data Management

- PostgreSQL integration.
- Database-backed persistence.
- Asset history tracking.
- Date-based filtering.
- Advanced reporting.
- PDF and Excel report generation.

### Frontend

- Advanced filtering and sorting.
- Interactive dashboards.
- Improved mobile responsiveness.
- User authentication.
- Role-based access control.

### Security and Scalability

- JWT-based authentication.
- Role-based permissions.
- Audit logging.
- Rate limiting.
- Background CSV processing.
- Structured monitoring and logging.
- Automated database backups.

---

## 🎓 Learning Outcomes

This project demonstrates practical experience with:

- Natural Language Processing.
- TF-IDF and cosine similarity.
- Rule-based entity extraction.
- Retrieval-Augmented Generation.
- LLM API integration.
- Evidence-based AI response generation.
- Hallucination verification.
- Deterministic data processing.
- Pandas data manipulation.
- FastAPI REST API development.
- React + FastAPI application development.
- CSV processing and validation.
- Automated testing with Pytest.
- API integration and deployment concepts.

---

## 📌 Project Information

| Category | Details |
|---|---|
| Project Name | ADiLE |
| Full Name | AI-Powered Asset Query & Reporting |
| Project Type | AI, NLP, RAG, and Asset Query Prototype |
| Backend Language | Python |
| Frontend Framework | React + FastAPI |
| API Framework | FastAPI |
| NLP | TF-IDF + Cosine Similarity |
| Entity Extraction | Rule-based |
| AI Integration | Groq |
| LLM Model | `openai/gpt-oss-120b` |
| RAG | Retrieval-Augmented Generation |
| Data Processing | Pandas |
| Storage | CSV |
| Testing | Pytest |
| Scope | Educational proof of concept |

---

## 👨‍💻 Author

**Atef Ahabab**

Computer Science & Engineering  
Software Development · Software Quality Assurance · AI & Cloud Technologies

- GitHub: https://github.com/Atef123Ahabab
- Project Repository: https://github.com/Atef123Ahabab/ADiLE
- Live Application: https://spectrum-dollhouse-uproar.ngrok-free.dev/

---

<p align="center">
  <strong>ADiLE — Making Asset Information Accessible Through Natural Language and Verified AI.</strong>
</p>

<p align="center">
  ⭐ If you find this project interesting, consider giving the repository a star!
</p>


## AI Approach

ADiLE uses a two-path architecture:

1. **Deterministic path (default, asset CSVs):**
   - TF-IDF + cosine similarity classifies intent (`count`, `sum`, `list`, `unknown`)
   - Extracts entities: centre, status, asset type, asset ID
   - Computes the exact answer from the CSV — no AI involved in arithmetic
   - Gemini (`gemini-3.5-flash-lite`) then produces a natural-language answer
   - The answer is **verified** against the deterministic result — numbers must match, IDs must exist in the dataset

2. **Freeform path (any uploaded CSV):**
   - The user uploads any CSV via `POST /api/upload-csv`
   - The dataset is stored in memory; no schema is enforced
   - Questions route to Gemini with the CSV rows as context
   - `rag_verified: true` for freeform responses (no deterministic result to verify against)

The key is loaded from `.adile.secrets.toml` (ignored by git). No secrets are committed.

## Limitations

- **Warranty / unknown questions:** Gemini responds with `"Insufficient data."` — no invented answers
- **Freeform mode is session-only:** uploading a CSV replaces the in-memory dataset until uvicorn restarts
- **Table rendering is fixed-schema:** the frontend renders `Asset ID / Asset / Centre / Status / Value (RM)`; freeform CSVs with different columns answer questions but blank table cells
- **ngrok URL is temporary:** live demo depends on your Mac being awake with uvicorn + vite + ngrok running. For a permanent deployment, see the deployment notes below


## Test Datasets

The `tests/data/` folder contains example CSVs you can drag onto the UI to test the freeform capability:

| File | Schema | What it demonstrates |
|---|---|---|
| `test_asset_alt.csv` | `Asset ID, Asset, Centre, Status, Value (RM)` | Asset-style CSV with `T001` prefix IDs → total RM 9,500 |
| `test_kaggle.csv` | `product, year, revenue_usd, region` | Arbitrary schema → North revenue = 420,000 USD |
| `test_sales.csv` | `order_id, customer, country, product, quantity, price_usd, order_date` | Sales records with dates → Malaysia revenue = 14,100 USD |
| `test_employees.csv` | `Employee ID, Name, Department, Role, Salary (RM), Joining Date` | Employee records → avg Engineering salary = 8,566.67 RM |

**How to test:**
1. Open the live URL in Chrome
2. Drag any of these files onto the UI dropzone
3. Ask a question in `mode: rag` — Gemini will answer from the uploaded rows
4. To restore the canonical 8-row dataset, restart uvicorn or upload `data/assets.csv`
