# ADiLE — AI-Powered Asset Query & Reporting

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/React_19-Vite_8-61DAFB?style=for-the-badge&logo=react&logoColor=black" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-Data_Processing-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/Scikit--learn-NLP-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Gemini-LLM_Integration-4285F4?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Pytest-28_Tests-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" />
  <img src="https://img.shields.io/badge/Deployment-Streamlit_Cloud-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
</p>

<p align="center">
  <strong>Natural Language Asset Queries · Deterministic Data Processing · Verified AI Answers</strong>
</p>

**Repository:** [Atef123Ahabab/ADiLE](https://github.com/Atef123Ahabab/ADiLE)  
**Live Application:** [adile-asset-ai.streamlit.app](https://adile-asset-ai.streamlit.app)

ADiLE is an AI-powered asset query and reporting prototype that allows users to ask natural-language questions about asset records and receive answers supported by actual dataset records.

The system combines **TF-IDF intent classification, rule-based entity extraction, deterministic Pandas calculations, Groq-powered LLM interpretation, and retrieval-augmented answer verification**.

Users can ask questions, retrieve matching assets, calculate acquisition values, inspect supporting records, edit the dataset, and upload replacement CSV files.

> **Core principle:** The AI interprets and explains the question, but the dataset and deterministic processing engine remain the source of truth for numerical results.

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
10. [Supported Queries and Entities](#-supported-queries-and-entities)
11. [Evidence and RAG Verification](#-evidence-and-rag-verification)
12. [FastAPI Documentation](#-fastapi-documentation)
13. [CSV Upload and Dataset Management](#-csv-upload-and-dataset-management)
14. [Automated Testing](#-automated-testing)
15. [Demo Guide](#-demo-guide)
16. [Security and Secret Management](#-security-and-secret-management)
17. [Deployment](#-deployment)
18. [Limitations](#-limitations)
19. [Future Improvements](#-future-improvements)
20. [Project Information](#-project-information)

---

## 📖 Project Overview

ADiLE is designed to simplify asset information retrieval through natural-language interaction.

Instead of manually searching through spreadsheets, users can ask questions such as:

- How many laptops are at the Johor centre?
- Which assets need maintenance?
- What is the total acquisition value in Kuala Lumpur?
- Which projectors are available?
- When does the warranty for A001 expire?
- What equipment is broken?

The application interprets the question, identifies relevant filters, retrieves matching asset records, and calculates the answer using the current dataset.

### How It Works

1. **Natural-language input:** The user submits a question in English.
2. **NLP interpretation:** The system identifies the intended operation and extracts relevant asset filters.
3. **Data retrieval:** Matching records are selected from the current CSV dataset.
4. **Deterministic processing:** Pandas calculates counts, sums, and matching records.
5. **AI-assisted explanation:** The optional Groq integration can interpret unfamiliar phrasing and generate a response based on retrieved evidence.
6. **Verification:** The generated answer is checked against deterministic results before it is accepted.
7. **Evidence presentation:** The interface displays the answer and supporting records.

### Project Scope

ADiLE is an educational proof of concept for AI-assisted asset querying and reporting.

It uses a local CSV dataset and does not require a cloud database. The application includes a Streamlit interface and a FastAPI backend for API-based access.

It is not intended to replace a complete enterprise asset-management platform.

---

## ✨ Key Features

### 🧠 1. Natural Language Processing

- English-language asset queries.
- Text normalization.
- TF-IDF vectorization.
- Cosine similarity-based intent classification.
- Rule-based entity extraction.
- Intent confidence scoring.
- Domain-word validation.
- Unknown and unsupported query handling.

### 🤖 2. Groq LLM Integration

- Optional Groq API integration.
- LLM-assisted interpretation of unfamiliar questions.
- JSON-based intent and filter extraction.
- Natural-language answer synthesis.
- Evidence-constrained generation.
- Graceful fallback when the API key is unavailable.

### 🔎 3. Retrieval-Augmented Answer Generation

- Retrieves relevant asset records.
- Uses retrieved records as the evidence context.
- Generates concise natural-language answers.
- Checks referenced Asset IDs against retrieved records.
- Checks numerical amounts against deterministic calculations.
- Rejects unverified generated answers.

### 📊 4. Evidence-Based Reporting

- Displays matching Asset IDs.
- Shows supporting dataset records.
- Provides arithmetic calculations for SUM queries.
- Displays detected intent and extracted filters.
- Provides an NLP interpretation panel.
- Distinguishes deterministic answers from Groq-assisted answers.

### 📁 5. Dataset Management

- Editable asset records.
- CSV dataset upload.
- Dataset schema validation.
- Unique Asset ID validation.
- Numeric and non-negative value validation.
- Updated query results after dataset changes.
- CSV download support.

### ⚡ 6. Performance and Scalability

- Cached TF-IDF vectorization.
- Content-hash-based vector cache.
- Vectorized Pandas operations.
- Paginated asset retrieval.
- Delta-based dataset updates.
- Atomic CSV replacement.
- Virtualized frontend table support where implemented.

### 🧪 7. Automated Testing

- NLP classification tests.
- Entity extraction tests.
- Dataset mutation tests.
- API endpoint tests.
- RAG verification tests.
- CSV upload tests.
- Pagination and truncation tests.
- LLM-disabled and fallback scenarios.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main application and backend logic |
| Streamlit | Interactive browser interface |
| FastAPI | REST API backend |
| Pandas | Dataset processing and calculations |
| Scikit-learn | TF-IDF and cosine similarity |
| Groq | LLM inference provider |
| `gemini-3.5-flash-lite` | Model used for RAG answer synthesis |
| Pydantic | API request and response validation |
| Pytest | Automated testing |
| CSV | Local dataset storage |
| Uvicorn | FastAPI application server |
| Git | Version control |
| GitHub | Source-code hosting |
| Streamlit Community Cloud | Live application hosting |

**AI architecture:** The system combines conventional NLP and deterministic data processing with optional LLM-based interpretation and answer synthesis. The LLM does not replace the deterministic calculation engine.

---

## 🏗️ System Architecture

ADiLE uses a layered architecture to separate question interpretation, data retrieval, numerical computation, and generated-answer verification.

```mermaid
flowchart TD
    A[User Question] --> B[Text Normalization]
    B --> C[Layer 1: TF-IDF + Rules]

    C --> D{Intent Recognized?}

    D -->|Yes| E[Extract Entities and Filters]
    D -->|No| F[Layer 2: Groq Fallback]

    F --> E
    E --> G[Dataset Retrieval]
    G --> H[Deterministic Pandas Processing]

    H --> I[Verified Numerical Result]
    G --> J[Layer 3: RAG Synthesis]
    I --> J

    J --> K[Layer 4: Answer Verification]
    K --> L{Verification Passed?}

    L -->|Yes| M[Verified Natural-Language Answer]
    L -->|No| N[Discard Generated Answer]

    N --> O[Deterministic Answer]
    M --> P[Result + Evidence]
    O --> P
    I --> P
```

### Architecture Principles

- The dataset is the source of truth.
- Numerical calculations are performed using Pandas.
- LLM-generated values are not trusted automatically.
- Retrieved records provide the evidence context.
- Generated answers must pass verification.
- Missing AI credentials should not prevent deterministic functionality.

---

## 📂 Project Structure

```text
ADiLE/
│
├── api/
│   ├── main.py
│   │   └── FastAPI application and endpoints
│   │
│   ├── schemas.py
│   │   └── Pydantic request and response models
│   │
│   ├── services.py
│   │   └── Asset service and application facade
│   │
│   └── storage.py
│       └── CSV loading, saving, and upload validation
│
├── src/
│   ├── __init__.py
│   ├── nlp_engine.py
│   │   └── TF-IDF, rules, intent classification,
│   │       entity extraction, and Groq fallback
│   │
│   ├── rag_engine.py
│   │   └── Retrieval, answer synthesis, and verification
│   │
│   └── llm_provider.py
│       └── Groq client and LLM provider functions
│
├── data/
│   └── assets.csv
│       └── Synthetic asset dataset
│
├── tests/
│   ├── test_nlp_engine.py
│   │   └── NLP and intent-classification tests
│   │
│   └── test_rag_api.py
│       └── API, upload, pagination, and RAG tests
│
├── .streamlit/
│   ├── config.toml
│   │   └── Streamlit configuration
│   │
│   └── secrets.toml
│       └── Local secrets (git-ignored)
│
├── app.py
│   └── Streamlit user interface
│
├── requirements.txt
│   └── Python dependencies
│
├── .gitignore
│
└── README.md
```

### Main Components

| File | Responsibility |
|---|---|
| `app.py` | Streamlit UI, asset queries, dataset management |
| `src/nlp_engine.py` | NLP interpretation and deterministic query processing |
| `src/rag_engine.py` | RAG retrieval, generation, and verification |
| `src/llm_provider.py` | Groq provider integration |
| `api/main.py` | FastAPI endpoints |
| `api/schemas.py` | API schemas |
| `api/services.py` | Asset-processing service layer |
| `api/storage.py` | CSV storage and upload handling |
| `data/assets.csv` | Source dataset |
| `tests/test_nlp_engine.py` | NLP tests |
| `tests/test_rag_api.py` | API and RAG tests |

---

## 📊 Dataset Schema

The primary dataset is stored in:

```text
data/assets.csv
```

It contains eight synthetic asset records.

### Dataset Fields

| Column | Description |
|---|---|
| `Asset ID` | Unique asset identifier in A### format |
| `Asset` | Asset category |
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

<sub>All records are fictional and intended for demonstration. Asset values are expressed in Malaysian Ringgit (RM).</sub>

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or later.
- pip.
- Git.
- A compatible operating system.
- A Groq API key for optional LLM functionality.

### 1. Clone the Repository

```bash
git clone https://github.com/Atef123Ahabab/ADiLE.git
cd ADiLE
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate the Environment

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows PowerShell**

```powershell
venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Tests

```bash
pytest -v
```

### 6. Start the Streamlit Application

```bash
streamlit run app.py
```

Open the local application:

```text
http://localhost:8501
```

The Streamlit application can also be accessed through the live deployment:

https://adile-asset-ai.streamlit.app

---

## 🔐 Environment Configuration

ADiLE uses an optional Groq API key for LLM-assisted intent interpretation and RAG answer synthesis.

### Environment Variables

| Variable | Used By | Purpose |
|---|---|---|
| `GROQ_API_KEY` | LLM provider and NLP/RAG components | Enables Groq fallback and RAG synthesis |
| `GEMINI_API_KEY` | Legacy | Previously used configuration; not required by the current Groq architecture |

### Local Streamlit Configuration

Create:

```text
.streamlit/secrets.toml
```

Add:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Keep this file out of version control.

### FastAPI / CLI Environment

Set the key in the shell:

```bash
export GROQ_API_KEY="YOUR_GROQ_API_KEY"
```

The backend and LLM provider read the key from the runtime environment.

### Streamlit Community Cloud

1. Open the deployed application dashboard.
2. Select **Manage app**.
3. Open **Settings → Secrets**.
4. Add the following configuration:

```toml
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Do not paste an actual API key into the repository, README, source code, screenshots, or public issue reports.

---

## 🧠 Four-Layer AI Architecture

ADiLE uses four distinct processing layers to combine natural-language understanding with evidence-based answer generation.

| Layer | Component | Responsibility |
|---|---|---|
| 1 | TF-IDF + Rules | Intent classification and entity extraction |
| 2 | Groq Fallback | Interprets questions not confidently understood by the primary NLP engine |
| 3 | RAG Synthesis | Retrieves relevant asset records and generates an evidence-based explanation |
| 4 | Hallucination Verification | Checks generated Asset IDs and numerical amounts against deterministic evidence |

### Layer 1 — TF-IDF and Rule-Based NLP

**Implementation:** `src/nlp_engine.py`

The primary NLP engine interprets questions using TF-IDF vectorization, cosine similarity, and rule-based extraction.

Supported intents:

- `count`
- `sum`
- `list`
- `unknown`

The engine extracts relevant filters:

- Asset category.
- Centre.
- Status.
- Asset ID.

This layer provides fast, deterministic interpretation without requiring an external LLM request.

### Layer 2 — Groq Intent Fallback

**Implementation:** `src/nlp_engine.py` and `src/llm_provider.py`

The Groq fallback is used when:

- The primary TF-IDF engine returns `unknown`.
- A valid `GROQ_API_KEY` is configured.

The LLM receives the question and returns structured intent and filter information.

It does not calculate asset counts, totals, or acquisition values.

### Layer 3 — RAG Answer Synthesis

**Implementation:** `src/rag_engine.py`

The RAG engine retrieves relevant asset records from the current dataset.

The retrieved context is passed to the Groq model:

```text
openai/gpt-oss-120b
```

The model generates a concise natural-language explanation based on the available records.

The retrieval process uses TF-IDF and cosine similarity to identify relevant asset rows.

The retrieval configuration uses:

```text
top_k = 8
```

The model is instructed not to invent asset identifiers, numerical values, or unsupported information.

### Layer 4 — Hallucination Verification

**Implementation:** `src/rag_engine.py`

Generated answers are checked before they are accepted.

The verification process includes:

1. Extracting Asset IDs from the generated response.
2. Checking each referenced ID against the retrieved Asset ID allow-list.
3. Extracting numerical RM amounts.
4. Comparing generated amounts against the deterministic calculation.
5. Rejecting generated text when verification fails.

The relevant response fields include:

```text
rag_available
rag_verified
rag_source
rag_answer
rag_reason
```

If verification fails, the generated answer is discarded:

```text
rag_verified = false
rag_answer = null
```

The deterministic answer remains the source of truth.

### Graceful Degradation

If the Groq API key is missing or the service is unavailable:

- Layer 1 continues to process supported queries.
- Layer 2 is skipped.
- Layer 3 is unavailable.
- Deterministic results remain available.
- The application does not need an active LLM connection to perform its core calculations.

> The LLM is allowed to generate an incorrect explanation, but the verification layer is designed to prevent unverified results from being presented as trusted answers.

---

## 🔎 Supported Queries and Entities

### Supported Query Types

| Intent | Description | Example |
|---|---|---|
| `count` | Counts matching assets | How many laptops are in Johor? |
| `sum` | Calculates total acquisition value | What is the total asset value in Kuala Lumpur? |
| `list` | Displays matching asset records | Show all available projectors. |

### Entity Extraction

| Entity | Supported Values |
|---|---|
| Asset Category | Laptop, Computer, Projector, Printer, Scanner |
| Centre | Johor, Kuala Lumpur, KL, Selangor |
| Status | Available, In use, Maintenance, Under repair |
| Asset ID | A001-style identifiers |

### Example Entity Normalization

| User Input | Normalized Value |
|---|---|
| computer | Laptop |
| printers | Printer |
| KL | Kuala Lumpur |
| under repair | Maintenance |

### Unsupported Queries

A query is unsupported when the requested information is not represented in the dataset.

Example:

```text
When does the warranty for A001 expire?
```

The current dataset does not include warranty information, so the system should return an unavailable response.

### Unknown Queries

A query is unknown when the system cannot confidently identify a supported asset operation.

Example:

```text
What is the weather forecast tomorrow?
```

The system should return an unknown-intent response instead of fabricating an asset result.

---

## 🔍 Evidence and RAG Verification

ADiLE separates deterministic calculation from natural-language generation.

Every successful deterministic query is based on the current dataset.

### Example SUM Query

**Question:**

```text
What is the total acquisition value in Kuala Lumpur?
```

**Matching records:**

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

The retrieved rows allow users to independently verify the result.

### Verification Rules

| Verification | Expected Behavior |
|---|---|
| Asset ID validation | Every generated Asset ID must belong to the retrieved records |
| Amount validation | Generated RM amounts must match the deterministic result |
| Verification failure | Discard generated answer |
| Missing Groq API key | Use deterministic processing |
| Empty retrieval | Do not generate an unsupported evidence-based answer |

### RAG Response Example

The `/rag-ask` endpoint returns a structured response.

```json
{
  "deterministic": {
    "success": true,
    "intent": "sum",
    "result": 8300,
    "records": [],
    "filters": {
      "asset": null,
      "centre": "Kuala Lumpur",
      "status": null,
      "asset_id": null
    }
  },
  "rag_available": true,
  "rag_verified": true,
  "rag_source": "groq",
  "rag_answer": "Total acquisition value in Kuala Lumpur is RM 8,300 across assets A004, A005, A006.",
  "rag_reason": null,
  "retrieved": []
}
```

The example illustrates the response structure; the actual `records` and `retrieved` arrays contain returned dataset records.

**`rag_source` values:**

- `groq` — Groq was used and the generated answer was verified.
- `none` — LLM unavailable; deterministic processing is used.

---

## 📡 FastAPI Documentation

The FastAPI backend provides REST endpoints for querying, retrieving, updating, and uploading asset records.

**Main implementation:** `api/main.py`

### API Endpoint Reference

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/ask` | Deterministic NLP query with optional Groq fallback |
| POST | `/rag-ask` | Full RAG query with answer verification |
| GET | `/assets` | Paginated asset retrieval |
| PUT | `/assets` | Update asset records |
| POST | `/upload-csv` | Upload and validate a CSV dataset |
| GET | `/health` | Application health and configuration information |

### 1. POST `/ask`

Processes a natural-language question using the deterministic NLP engine and optional Groq intent fallback.

### 2. POST `/rag-ask`

Runs the full retrieval, generation, and verification workflow.

The response includes:

- Deterministic result.
- RAG availability.
- Verification status.
- RAG source.
- Generated answer.
- Verification reason.
- Retrieved records.

### 3. GET `/assets`

Retrieves asset records with pagination.

| Setting | Value |
|---|---:|
| Default page size | 50 |
| Maximum page size | 500 |

### 4. PUT `/assets`

Supports asset record updates through the API.

The documented implementation uses delta row updates so only changed rows need to be written.

### 5. POST `/upload-csv`

Accepts CSV dataset uploads and performs validation before updating the stored dataset.

### 6. GET `/health`

Returns application health information, including:

- Dataset row count.
- Maximum API upload size.
- RAG enabled status.

### Interactive API Documentation

When the FastAPI backend is running, open:

```text
http://localhost:8000/docs
```

---

## 📤 CSV Upload and Dataset Management

ADiLE supports uploading a replacement CSV dataset and editing asset records.

### Streamlit CSV Upload

The Streamlit interface provides an uploader in the **Upload New Dataset (CSV)** section.

The upload workflow is:

1. User selects a CSV file.
2. The application validates the dataset schema.
3. The validated CSV is written to the configured dataset location.
4. The asset service refreshes its cache.
5. The Streamlit interface reruns to display updated data.

### Required CSV Schema

```text
Asset ID,Asset,Centre,Status,Value (RM)
```

All required columns must be present.

### Streamlit Upload Limit

The Streamlit uploader is configured through:

```toml
[server]
maxUploadSize = 500
```

This sets the configured Streamlit upload limit to 500 MB.

### FastAPI Upload Limit

The FastAPI backend has a separate configuration:

| Variable | Default | Purpose |
|---|---:|---|
| `ADILE_MAX_UPLOAD_MB` | 25 | Maximum CSV upload size for the API |

The Streamlit and FastAPI upload limits are separate settings.

### Other Backend Configuration

| Variable | Default | Purpose |
|---|---|---|
| `ADILE_DATA_FILE` | `data/assets.csv` | CSV dataset location |
| `ADILE_MAX_UPLOAD_MB` | `25` | API upload size limit |
| `FRONTEND_ORIGIN` | `http://localhost:5173` | Allowed frontend origin |
| `GROQ_API_KEY` | Unset | Enables optional LLM functionality |

### Data Validation

The application validates:

- Required column presence.
- Asset ID format.
- Unique Asset IDs.
- Non-empty asset fields.
- Numeric asset values.
- Non-negative asset values.

Invalid data should not replace the existing valid dataset.

### Important: Cloud Persistence

Streamlit Community Cloud uses an ephemeral filesystem.

Uploaded changes may be lost when the application restarts or a new deployment is made. After a reset, the dataset returns to the version available in the repository.

Persistent multi-user dataset storage would require a database or another persistent storage service.

---

## 🧪 Automated Testing

ADiLE includes an automated test suite containing **28 tests**.

<details>
<summary><strong>Test suite summary</strong></summary>

| Test File | Tests | Coverage |
|---|---:|---|
| `tests/test_nlp_engine.py` | 10 | TF-IDF intent classification, filters, mutations, unknown queries, disabled LLM fallback |
| `tests/test_rag_api.py` | 18 | API behavior, RAG verification, CSV upload, pagination, truncation, performance, and fallback scenarios |
| **Total** | **28** | **NLP, API, RAG, and data-management functionality** |

</details>

### Test Result

```text
28 passed, 2 warnings
```

### Run the Test Suite

```bash
pytest -v
```

The test suite covers:

- Intent classification.
- Asset filter extraction.
- Count and sum calculations.
- Dataset mutation.
- Unsupported warranty queries.
- Unknown-intent handling.
- API endpoint behavior.
- RAG verified and rejected paths.
- RAG-disabled behavior.
- CSV upload validation.
- Pagination and response truncation.
- Performance-related scenarios.

### Important Test Principle

The dataset mutation tests verify that results are calculated from current data rather than hard-coded values.

LLM calls are mocked in the automated tests, so a live Groq API key is not required to execute the test suite.

---

## 🎬 Demo Guide

The following demonstration sequence showcases the application's main capabilities.

### Step 1 — Launch the Application

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

Alternatively, use the live application:

https://adile-asset-ai.streamlit.app

### Step 2 — COUNT Query

**Question:**

```text
How many laptops are at the Johor centre?
```

**Expected result:**

```text
2
```

Matching Asset IDs:

```text
A001
A002
```

### Step 3 — LIST Query

**Question:**

```text
Which assets need maintenance?
```

**Expected records:**

```text
A003
A006
```

### Step 4 — SUM Query

**Question:**

```text
What is the total acquisition value in Kuala Lumpur?
```

**Expected result:**

```text
RM 8,300
```

Show the supporting records and arithmetic calculation.

### Step 5 — Groq Fallback

**Question:**

```text
What equipment is broken?
```

Expected interpretation:

```text
Answered by: Groq fallback
Intent: list
Status: Maintenance
```

This demonstrates the optional LLM interpretation path when the primary classifier cannot confidently interpret the phrasing.

### Step 6 — Unsupported Query

**Question:**

```text
When does the warranty for A001 expire?
```

Expected behavior:

```text
Warranty information is unavailable.
```

The dataset does not contain warranty fields.

### Step 7 — Unknown Query

**Question:**

```text
What is the weather forecast tomorrow?
```

Expected behavior:

```text
Unknown intent
```

The application should not generate an unrelated asset answer.

### Step 8 — Dynamic Dataset Update

Change the value of A001:

```text
Original value: RM 3,000
Updated value:  RM 5,000
```

Save the changes and ask:

```text
What is the total acquisition value in Johor?
```

**Expected result:**

```text
RM 5,000 + RM 3,500 + RM 2,200 = RM 10,700
```

This demonstrates that the answer is calculated from the updated dataset.

---

## 🔐 Security and Secret Management

ADiLE uses runtime secret configuration for API credentials.

### API Key Protection

The Groq API key should never be committed to:

- GitHub repositories.
- Python source files.
- Test files.
- Public logs.
- Commit messages.
- Documentation examples containing real credentials.

### Runtime Secret Sources

| Component | Secret Source |
|---|---|
| Streamlit | `st.secrets` or supported runtime environment configuration |
| FastAPI | `os.environ` |
| CLI | Environment variables |
| Automated tests | Mocked LLM calls |

### Git Ignore Configuration

The following files should be excluded from version control:

```gitignore
.streamlit/secrets.toml
.env
.env.*
venv/
__pycache__/
.pytest_cache/
*.pyc
```

### Recommended Security Practices

- Use a separate API key for development and production.
- Rotate credentials if they are accidentally exposed.
- Restrict file upload sizes.
- Validate CSV schema and values before saving.
- Avoid exposing sensitive exception messages.
- Use appropriate CORS restrictions for the API.
- Protect shared datasets against concurrent write conflicts.
- Use persistent, access-controlled storage for confidential asset data.

### Graceful API Failure

If the Groq API key is missing or the API request fails, the application should fall back to deterministic processing instead of depending on the LLM for basic asset queries.

---

## ⚡ Scalability and Performance

The application includes several implementation approaches intended to improve efficiency.

| Concern | Implementation |
|---|---|
| Repeated TF-IDF fitting | Content-hash-based vector cache |
| Large CSV processing | Vectorized Pandas operations |
| Concurrent CSV writes | Threading lock |
| Partial file writes | Temporary file followed by atomic replacement |
| Asset retrieval | Paginated API |
| Maximum API page size | 500 records |
| Dataset updates | Delta row updates |
| RAG retrieval | Top-k relevant asset records |
| RAG verification | Asset ID and numerical amount checks |
| LLM usage | Optional, only when configured |

### TF-IDF Caching

The implementation uses a content-based cache identified by a dataset hash.

This avoids repeating the vectorizer fitting step when the underlying dataset has not changed.

### CSV Write Safety

The storage implementation uses a write lock and temporary-file replacement to reduce the risk of partial dataset writes.

### Important Scalability Boundary

ADiLE is still a CSV-backed prototype. Caching, pagination, and upload controls improve its operation, but they do not make it equivalent to a database-backed, distributed production asset-management system.

---

## 🌐 Deployment

### Live Streamlit Application

| Environment | URL | Provider |
|---|---|---|
| Production Streamlit App | [adile-asset-ai.streamlit.app](https://adile-asset-ai.streamlit.app) | Streamlit Community Cloud |
| Source Repository | [Atef123Ahabab/ADiLE](https://github.com/Atef123Ahabab/ADiLE) | GitHub |
| FastAPI Backend | Run locally or deploy separately | Uvicorn |

### Streamlit Deployment

The application is available at:

https://adile-asset-ai.streamlit.app

For the Groq functionality, configure the `GROQ_API_KEY` through the Streamlit application secrets settings.

### Running the FastAPI Backend Locally

From the repository root:

```bash
uvicorn api.main:app --reload --port 8000
```

The API is available at:

```text
http://localhost:8000
```

Interactive documentation:

```text
http://localhost:8000/docs
```

The backend can be deployed separately from Streamlit if an independent API hosting environment is configured.

---

## ⚠️ Limitations

ADiLE is a focused proof of concept rather than a complete production asset-management platform.

| Limitation | Explanation |
|---|---|
| Small sample dataset | Includes eight synthetic asset records |
| English-language queries | Current examples and entity mappings target English |
| CSV persistence | Does not provide full database-backed persistence |
| Ephemeral cloud storage | Streamlit Cloud may reset uploaded dataset changes |
| No authentication | Does not provide a complete multi-user identity system |
| No enterprise permissions | No complete organization-based access-control model |
| Limited entity vocabulary | Supports predefined asset categories, centres, statuses, and IDs |
| No warranty fields | Warranty-related queries cannot be answered from the current schema |
| LLM dependency | Optional Groq features require a valid API key and service availability |
| Prototype scale | Not designed as a distributed enterprise asset platform |

---

## 🔮 Future Improvements

### NLP and AI

- Semantic embeddings for more flexible paraphrase handling.
- Expanded intent classification.
- Improved entity recognition.
- Multilingual natural-language queries.
- Better handling of ambiguous questions.
- More extensive verification of generated responses.

### Data and Reporting

- Database-backed persistence.
- PostgreSQL or SQLite integration.
- Date fields and date-range queries.
- PDF report generation.
- Advanced asset analytics.
- Larger dataset support.
- More detailed filtering and reporting.

### Application Development

- React and Vite frontend.
- Improved chat-style query interface.
- Multi-user authentication.
- Role-based access control.
- Audit logs.
- Concurrent editing support.
- Integration with an existing asset-management platform.

### Scalability

- DuckDB or database-backed processing for larger datasets.
- Chunked CSV uploads.
- Persistent object storage.
- Background processing for large imports.
- More comprehensive monitoring and logging.

---

## 📌 Project Information

| Category | Details |
|---|---|
| Project Name | ADiLE |
| Full Name | AI-Powered Asset Query & Reporting |
| Project Type | NLP + RAG Asset Query Prototype |
| Programming Language | Python |
| User Interface | Streamlit |
| Backend | FastAPI |
| NLP Technique | TF-IDF + Cosine Similarity |
| Entity Extraction | Rule-Based |
| LLM Provider | Groq |
| LLM Model | `openai/gpt-oss-120b` |
| RAG Engine | Retrieval + Answer Synthesis |
| Verification | Asset ID allow-list + Amount Matching |
| Data Processing | Pandas |
| Dataset | Local CSV |
| Testing Framework | Pytest |
| Automated Tests | 28 |
| Deployment | Streamlit Community Cloud |
| Project Scope | Educational Proof of Concept |

---

## 🎓 Learning Outcomes

This project demonstrates practical experience with:

- Natural Language Processing.
- Text normalization.
- TF-IDF vectorization.
- Cosine similarity.
- Intent classification.
- Rule-based entity extraction.
- Large Language Model integration.
- Retrieval-Augmented Generation.
- Deterministic data processing.
- Hallucination verification.
- REST API development.
- FastAPI backend architecture.
- Streamlit application development.
- CSV upload and validation.
- Automated acceptance testing.
- API testing.
- Data integrity and traceability.
- AI-assisted application engineering.

---

## 👨‍💻 Author

**Atef Ahabab**

Computer Science & Engineering | Software Development | AI & NLP

- **GitHub:** [Atef123Ahabab](https://github.com/Atef123Ahabab)
- **Project Repository:** [ADiLE](https://github.com/Atef123Ahabab/ADiLE)
- **Live Application:** [ADiLE on Streamlit](https://adile-asset-ai.streamlit.app)

---

<p align="center">
  <strong>ADiLE — Making Asset Information Accessible Through Natural Language and Verified AI.</strong>
</p>

<p align="center">
  ⭐ If you find this project interesting, consider giving the repository a star!
</p>