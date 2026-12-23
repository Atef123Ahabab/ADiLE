# ADiLE — AI-Powered Asset Query & Reporting

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python"/>
&#x20; \<img src="[https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge\&logo=react\&logoColor=black)" alt="React"/>
&#x20; \<img src="[https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge\&logo=vite\&logoColor=white)" alt="Vite"/>
&#x20; \<img src="[https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge\&logo=typescript\&logoColor=white)" alt="TypeScript"/>
&#x20; \<img src="[https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white](https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?style=for-the-badge\&logo=tailwindcss\&logoColor=white)" alt="Tailwind CSS"/>
&#x20; \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge\&logo=fastapi\&logoColor=white)" alt="FastAPI"/>
&#x20; \<img src="[https://img.shields.io/badge/Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white](https://img.shields.io/badge/Gemini-AI-4285F4?style=for-the-badge\&logo=google\&logoColor=white)" alt="Gemini"/>
&#x20; \<img src="[https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white](https://img.shields.io/badge/Pytest-Testing-0A9EDC?style=for-the-badge\&logo=pytest\&logoColor=white)" alt="Pytest"/>
\</p>

\<p align="center">
&#x20; \<strong>Natural Language Asset Queries · Intelligent Data Retrieval · Verified AI Answers\</strong>
\</p>

\<p align="center">
&#x20; \<a href="[https://github.com/Atef123Ahabab/ADiLE](https://github.com/Atef123Ahabab/ADiLE)">GitHub Repository\</a>
\</p>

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
13. [Frontend](#-frontend)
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

**ADiLE (AI-Powered Asset Query & Reporting)** is an AI-assisted asset information retrieval and reporting prototype. It enables users to interact with asset records using natural-language questions instead of manually searching spreadsheets or database tables.

The application combines Natural Language Processing (NLP), deterministic data processing, Retrieval-Augmented Generation (RAG), and answer verification to provide useful, evidence-based responses.

Users can ask questions such as:

- How many laptops are available at the Johor centre?
- Which assets require maintenance?
- What is the total acquisition value in Kuala Lumpur?
- Which projectors are currently available?
- What equipment is under repair?

ADiLE interprets the question, identifies relevant records, calculates results using the dataset, and optionally generates a natural-language explanation using an LLM.

### Core Principle

> AI helps interpret and explain information, but the underlying dataset and deterministic calculations remain the source of truth.

### Project Objectives

- Make asset information accessible through natural-language queries.
- Reduce manual spreadsheet searching.
- Provide deterministic and reproducible calculations.
- Use RAG to generate contextual explanations.
- Verify generated answers against actual asset records.
- Support CSV-based dataset updates.
- Provide a modern web interface and REST API.

---

## ✨ Key Features

### 1. Natural Language Processing

- English-language query interpretation.
- Text normalization.
- TF-IDF vectorization.
- Cosine similarity-based intent classification.
- Rule-based entity extraction.
- Asset category, centre, status, and ID recognition.
- Unknown and unsupported query handling.

### 2. AI-Powered Answer Generation

- Gemini integration through the `google-genai` SDK (model: `gemini-3.5-flash-lite`).
- Optional Groq fallback.
- Context-aware answer generation.
- Evidence-constrained prompts.
- Graceful degradation when an AI provider is unavailable.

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
- Asset ID citations.
- AI provider and verification status.
- Raw API response inspection.
- NLP debug panel showing detected intent, confidence, and extracted filters.

### 5. Asset Management

- Paginated asset retrieval.
- Asset record updates.
- CSV dataset upload.
- CSV download.
- Required-column validation.
- Inline asset editing with Edit / Save controls per row.
- Unique Asset ID validation.
- Numeric and non-negative value validation.

### 6. Modern Frontend

- React 19.
- Vite 8.
- TypeScript 5.
- Tailwind CSS v4.
- Zustand state management.
- Axios API communication.
- Markdown answer rendering.
- CSV drag-and-drop upload.
- Paginated asset table.
- Chat history management.
- Mode toggle between full RAG (`/rag-ask`) and deterministic-only (`/ask`) queries.

### 7. Automated Testing

The project includes a reported test suite of **28 tests**, covering NLP, API behavior, RAG verification, dataset upload, pagination, and fallback behavior.

---

## 🛠️ Technology Stack

| Layer           | Technology       | Purpose                            |
| --------------- | ---------------- | ---------------------------------- |
| Frontend        | React 19         | User interface                     |
| Frontend        | Vite 8           | Development and build tooling      |
| Frontend        | TypeScript 5     | Type safety                        |
| Frontend        | Tailwind CSS v4  | UI styling                         |
| Frontend        | Zustand          | Client-side state management       |
| Frontend        | Axios            | HTTP communication                 |
| Frontend        | React Markdown   | Markdown rendering                 |
| Frontend        | React Dropzone   | File upload                        |
| Frontend        | Lucide React     | Icons                              |
| Backend         | Python 3.10+     | Backend programming                |
| Backend         | FastAPI          | REST API framework                 |
| Backend         | Pydantic         | Data validation                    |
| Backend         | Uvicorn          | ASGI server                        |
| Data Processing | Pandas           | Data manipulation and calculations |
| NLP             | Scikit-learn     | TF-IDF and cosine similarity       |
| AI              | Google GenAI SDK | Gemini integration                 |
| AI              | Gemini           | RAG answer generation              |
| AI              | Groq             | Optional fallback provider         |
| Storage         | CSV              | Asset dataset                      |
| Testing         | Pytest           | Automated testing                  |

---

## 🏗️ System Architecture

ADiLE follows a layered architecture that separates query interpretation, data retrieval, deterministic processing, AI-generated explanations, and answer verification.

```mermaid
flowchart TD
    A[User Question] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Text Normalization]

    D --> E[Layer 1: TF-IDF and Rules]
    E --> F{Intent Recognized?}

    F -->|Yes| G[Entity Extraction]
    F -->|No| H[Optional Groq Fallback]
    H --> G

    G --> I[Asset Dataset Retrieval]
    I --> J[Pandas Processing]

    J --> K[Deterministic Result]
    I --> L[Layer 3: RAG Synthesis]

    K --> L
    L --> M[Gemini Answer Generation]

    M --> N[Layer 4: Verification]
    N --> O{Verification Passed?}

    O -->|Yes| P[Verified AI Answer]
    O -->|No| Q[Discard AI Answer]

    K --> R[Final Response]
    P --> R
    Q --> R

    R --> S[React Results and Evidence]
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

The following structure describes the documented application layout. Individual filenames may differ if your local implementation has changed.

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
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── index.css
│       ├── components/
│       │   ├── AnswerCard.tsx
│       │   ├── ChatHistory.tsx
│       │   ├── CsvUpload.tsx
│       │   ├── ErrorState.tsx
│       │   └── AssetTable.tsx
│       ├── lib/
│       │   ├── types.ts
│       │   └── api.ts
│       └── store/
│           └── chat.ts
│
├── tests/
│   ├── __init__.py
│   ├── test_nlp_engine.py
│   └── test_rag_api.py
│
│   └── secrets.toml
│
├── requirements.txt
├── .gitignore
└── README.md
```

### Main Components

| Component                                | Responsibility                                               |
| ---------------------------------------- | ------------------------------------------------------------ |
| `src/nlp_engine.py`                      | NLP interpretation, intent classification, entity extraction |
| `src/rag_engine.py`                      | Retrieval, AI synthesis, and answer verification             |
| `src/llm_provider.py`                    | Optional Groq integration                                    |
| `api/main.py`                            | FastAPI endpoints                                            |
| `api/schemas.py`                         | Request and response validation                              |
| `api/services.py`                        | Asset service operations                                     |
| `api/storage.py`                         | CSV storage and validation                                   |
| `frontend/src/App.tsx`                   | Main React application                                       |
| `frontend/src/components/AnswerCard.tsx` | Answer and evidence presentation                             |
| `frontend/src/components/AssetTable.tsx` | Asset table and pagination                                   |
| `frontend/src/components/CsvUpload.tsx`  | CSV upload interface                                         |
| `frontend/src/store/chat.ts`             | Chat state management                                        |
| `data/assets.csv`                        | Sample asset dataset                                         |

---

## 📊 Dataset Schema

ADiLE uses a CSV dataset containing asset information.

**Dataset location:** `data/assets.csv`

### Dataset Fields

| Column       | Description                            |
| ------------ | -------------------------------------- |
| `Asset ID`   | Unique asset identifier                |
| `Asset`      | Asset category or equipment type       |
| `Centre`     | Asset location                         |
| `Status`     | Current asset status                   |
| `Value (RM)` | Acquisition value in Malaysian Ringgit |

### Sample Dataset

| Asset ID | Asset     | Centre       | Status      | Value (RM) |
| -------- | --------- | ------------ | ----------- | ---------: |
| A001     | Laptop    | Johor        | Available   |      3,000 |
| A002     | Laptop    | Johor        | In use      |      3,500 |
| A003     | Projector | Johor        | Maintenance |      2,200 |
| A004     | Laptop    | Kuala Lumpur | Available   |      4,000 |
| A005     | Projector | Kuala Lumpur | Available   |      2,500 |
| A006     | Printer   | Kuala Lumpur | Maintenance |      1,800 |
| A007     | Projector | Selangor     | In use      |      2,400 |
| A008     | Scanner   | Selangor     | Available   |      1,200 |

All records above are synthetic demonstration data.

---

## 🚀 Getting Started

### Prerequisites

Install the following software:

- Python 3.10 or newer.
- Node.js 20.19+ or 22.12+.
- npm.
- Git.
- A Gemini API key for AI-powered RAG responses.
- A Groq API key if you intend to use the optional Groq fallback.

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

### 3. Install Backend Dependencies

```bash
pip install --upgrade pip

pip install -r requirements.txt
```

If the Google GenAI SDK is not already included in your requirements:

```bash
pip install google-genai
```

### 4. Install Frontend Dependencies

```bash
cd frontend

npm install

cd ..
```

### 5. Configure API Credentials

Set your Gemini API key as an environment variable:

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Optional Groq configuration:

```bash
export GROQ_API_KEY="YOUR_GROQ_API_KEY"
```

Never commit real API keys to GitHub.

### 6. Run Automated Tests

From the project root:

```bash
source venv/bin/activate

pytest -v
```

The documented test suite contains 28 tests. Your actual result may vary depending on the current code and environment.

### 7. Start the Backend

From the project root:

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

### 8. Start the Frontend

Open another terminal:

```bash
cd ADiLE/frontend

npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

The frontend communicates with the FastAPI backend through the configured development proxy.

---

## 🔐 Environment Configuration

ADiLE uses environment variables to configure AI providers, dataset storage, upload limits, and frontend communication.

| Variable              | Purpose                          |
| --------------------- | -------------------------------- |
| `GEMINI_API_KEY`      | Gemini API authentication        |
| `GROQ_API_KEY`        | Optional Groq API authentication |
| `ADILE_DATA_FILE`     | Custom asset dataset path        |
| `ADILE_MAX_UPLOAD_MB` | Maximum API CSV upload size      |
| `FRONTEND_ORIGIN`     | Allowed frontend origin for CORS |

### Example Environment Configuration

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

export GROQ_API_KEY="YOUR_GROQ_API_KEY"

export ADILE_DATA_FILE="data/assets.csv"

export ADILE_MAX_UPLOAD_MB=25

export FRONTEND_ORIGIN="http://localhost:5173"
```

For local development, you can store environment variables in a `.env` file if your application is configured to load it.

Example:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GROQ_API_KEY=YOUR_GROQ_API_KEY
ADILE_DATA_FILE=data/assets.csv
ADILE_MAX_UPLOAD_MB=25
FRONTEND_ORIGIN=http://localhost:5173
```

Make sure `.env` and `.env.*` are excluded from version control.

---

## 🧠 Four-Layer AI Architecture

ADiLE uses a layered approach to combine traditional NLP, optional LLM interpretation, RAG, and answer verification.

| Layer | Component      | Responsibility                                        |
| ----- | -------------- | ----------------------------------------------------- |
| 1     | TF-IDF + Rules | Intent classification and entity extraction           |
| 2     | Groq Fallback  | Optional interpretation of unsupported query phrasing |
| 3     | Gemini RAG     | Evidence-based answer synthesis                       |
| 4     | Verification   | Asset ID and numerical result validation              |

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

The optional Groq provider can help interpret questions when the primary NLP classifier cannot confidently identify the intent.

It returns structured interpretation information, such as:

- Intent.
- Asset category.
- Centre.
- Status.
- Other applicable filters.

It does not replace deterministic calculations.

### Layer 3 — Gemini RAG Synthesis

**File:** `src/rag_engine.py`

The RAG engine retrieves relevant asset records and combines them with deterministic results to generate a contextual explanation.

The generation process uses:

1. The original user question.
2. Retrieved asset records.
3. Relevant filters.
4. Deterministic calculations.
5. Instructions restricting unsupported claims.

The Gemini integration uses the `google-genai` SDK.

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

If an AI provider is unavailable or its API key is missing:

- The deterministic NLP engine remains available.
- Supported queries can still be processed.
- Numerical calculations continue to work.
- AI-generated explanations are unavailable.

---

## 🔎 Supported Queries

ADiLE supports several natural-language query types.

### Query Types

| Intent | Example                                        |
| ------ | ---------------------------------------------- |
| Count  | How many laptops are in Johor?                 |
| Sum    | What is the total asset value in Kuala Lumpur? |
| List   | Show all available projectors.                 |

### Supported Entities

| Entity   | Example Values                      |
| -------- | ----------------------------------- |
| Asset    | Laptop, Projector, Printer, Scanner |
| Centre   | Johor, Kuala Lumpur, Selangor       |
| Status   | Available, In use, Maintenance      |
| Asset ID | A001, A002, A003                    |

### Example Query Results

| Question                                 | Expected Result |
| ---------------------------------------- | --------------- |
| How many laptops are in Johor?           | 2               |
| Which assets require maintenance?        | A003, A006      |
| What is the total value in Kuala Lumpur? | RM 8,300        |
| Which projectors are available?          | A005            |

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

| Asset ID | Asset     | Centre       | Value (RM) |
| -------- | --------- | ------------ | ---------: |
| A004     | Laptop    | Kuala Lumpur |      4,000 |
| A005     | Projector | Kuala Lumpur |      2,500 |
| A006     | Printer   | Kuala Lumpur |      1,800 |

**Deterministic calculation:**

```text
RM 4,000 + RM 2,500 + RM 1,800 = RM 8,300
```

**Expected result:**

```text
Total acquisition value: RM 8,300.00
```

### Verification Rules

| Verification Rule   | Expected Behavior                                    |
| ------------------- | ---------------------------------------------------- |
| Asset ID validation | Referenced IDs must belong to the retrieved evidence |
| Amount validation   | Monetary claims must match deterministic results     |
| Invalid AI answer   | Generated answer is rejected                         |
| Missing API key     | Deterministic processing remains available           |
| Empty retrieval     | No unsupported evidence-based answer is generated    |

### Example RAG Response Structure

The following is an illustrative response structure; actual fields and values depend on the backend implementation.

```json
{
  "deterministic": {
    "success": true,
    "intent": "sum",
    "result": 8300.0,
    "calculation": "RM 4,000 + RM 2,500 + RM 1,800 = RM 8,300",
    "filters": {
      "centre": "Kuala Lumpur"
    }
  },
  "rag_available": true,
  "rag_verified": true,
  "rag_source": "gemini",
  "rag_answer": "The total acquisition value in Kuala Lumpur is RM 8,300.00.",
  "rag_reason": null
}
```

Possible `rag_source` values:

```text
gemini
groq
none
```

---

## 📡 FastAPI Documentation

ADiLE provides REST API endpoints for querying, managing, and retrieving asset information.

### API Endpoints

| Method | Endpoint      | Description                                              |
| ------ | ------------- | -------------------------------------------------------- |
| POST   | `/ask`        | Deterministic NLP query with optional LLM interpretation |
| POST   | `/rag-ask`    | RAG query with answer verification                       |
| GET    | `/assets`     | Paginated asset retrieval                                |
| PUT    | `/assets`     | Update asset records                                     |
| POST   | `/upload-csv` | Upload and validate a CSV dataset                        |
| GET    | `/assets.csv` | Download the current dataset                             |
| GET    | `/health`     | Backend health information                               |

### Interactive API Documentation

Start the backend and visit:

```text
http://localhost:8000/docs
```

FastAPI automatically provides interactive Swagger documentation.

### Pagination

The asset retrieval endpoint supports pagination.

| Setting           | Value |
| ----------------- | ----: |
| Default page size |    50 |
| Maximum page size |   500 |

Example:

```text
GET /assets?page=1&page_size=50
```

---

## 🎨 Frontend

ADiLE uses a modern React-based frontend built with Vite and TypeScript.

### Frontend Technology

- React 19.
- Vite 8.
- TypeScript 5.
- Tailwind CSS v4.
- Zustand.
- Axios.
- React Markdown.
- React Dropzone.
- Lucide React.

### Main UI Components

| Component         | Responsibility                                |
| ----------------- | --------------------------------------------- |
| `App.tsx`         | Main application layout                       |
| `AnswerCard.tsx`  | Displays answers, calculations, and citations |
| `ChatHistory.tsx` | Maintains conversation history                |
| `CsvUpload.tsx`   | CSV file upload interface                     |
| `ErrorState.tsx`  | Displays API and application errors           |
| `AssetTable.tsx`  | Displays paginated asset records              |

### Run the Frontend

```bash
cd frontend

npm install

npm run dev
```

Open:

```text
http://localhost:5173
```

### Production Build

```bash
npm run build
```

The production build is generated in:

```text
frontend/dist/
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

The CSV upload process should validate:

- Required columns.
- Unique Asset IDs.
- Valid numerical values.
- Non-negative asset values.
- Valid CSV structure.

### Upload Workflow

1. Open the asset management interface.
2. Select the CSV upload option.
3. Choose or drag and drop a CSV file.
4. The frontend sends the file to the backend.
5. The backend validates the dataset.
6. Valid data is saved.
7. The frontend refreshes the asset table.

### Upload Size

The FastAPI upload limit is configurable using:

```bash
ADILE_MAX_UPLOAD_MB=25
```

The actual configured value may differ between environments.

### Download Dataset

The current dataset can be downloaded through:

```text
GET /assets.csv
```

---

## 🧪 Automated Testing

The documented project test suite contains **28 tests**.

### Test Files

| File                       | Test Count | Coverage                                                 |
| -------------------------- | ---------: | -------------------------------------------------------- |
| `tests/test_nlp_engine.py` |         10 | NLP classification, filters, and query behavior          |
| `tests/test_rag_api.py`    |         18 | API endpoints, RAG verification, uploads, and pagination |
| **Total**                  |     **28** |                                                          |

### Run Tests

From the project root:

```bash
source venv/bin/activate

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

After starting the backend and frontend, try the following queries.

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

Submit a supported query while Gemini is configured.

The application should attempt to generate a contextual explanation based on the retrieved records and deterministic result.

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

- Open the asset table.
- Navigate between pages.
- Download the CSV dataset.
- Upload a valid CSV file.
- Confirm that the displayed records refresh.

---

## 🔐 Security

Security is important when handling asset records and API credentials.

### Protect API Keys

Never commit the following files:

```text
.env
.env.*
.adile.secrets.toml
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
.adile.secrets.toml

# Frontend dependencies
frontend/node_modules/
frontend/dist/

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
- Restrict CORS to trusted frontend origins.
- Avoid exposing sensitive server error details.
- Use HTTPS in production.
- Implement authentication and role-based access control before using real organizational data.
- Back up important datasets.

---

## 🌐 Deployment

ADiLE consists of two primary application components:

1. React frontend.
2. FastAPI backend.

They can be deployed separately.

### Frontend Deployment

Suggested hosting platforms:

- Vercel.
- Netlify.

Build command:

```bash
cd frontend

npm install

npm run build
```

Publish directory:

```text
frontend/dist/
```

### Backend Deployment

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

- Configure the frontend API base URL.
- Set the correct `FRONTEND_ORIGIN`.
- Configure API credentials securely.
- Use persistent storage for important asset data.
- Enable HTTPS.
- Add authentication and authorization.
- Configure backups and monitoring.

**Important:** A local CSV file is not a reliable permanent storage solution on hosting platforms with ephemeral filesystems. Use a persistent volume or database for production data.

---

## ⚠️ Limitations

| Limitation                | Explanation                                                        |
| ------------------------- | ------------------------------------------------------------------ |
| Small sample dataset      | The demonstration dataset contains eight synthetic records         |
| English-language focus    | Entity mappings primarily target English queries                   |
| CSV-based storage         | No full database-backed persistence                                |
| No authentication         | No complete user identity or access-control system                 |
| Limited entity vocabulary | Supported categories, centres, and statuses are predefined         |
| No warranty information   | Warranty-related questions cannot be answered from the sample data |
| External AI dependency    | AI-generated explanations require an available LLM provider        |
| Prototype scope           | Not designed as a complete enterprise asset-management platform    |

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
- React and TypeScript frontend development.
- Tailwind CSS.
- Zustand state management.
- CSV processing and validation.
- Automated testing with Pytest.
- API integration and deployment concepts.

---

## 📌 Project Information

| Category             | Details                                 |
| -------------------- | --------------------------------------- |
| Project Name         | ADiLE                                   |
| Full Name            | AI-Powered Asset Query & Reporting      |
| Project Type         | AI, NLP, RAG, and Asset Query Prototype |
| Backend Language     | Python                                  |
| Frontend Language    | TypeScript                              |
| Frontend             | React 19 + Vite 8                       |
| Styling              | Tailwind CSS v4                         |
| Backend Framework    | FastAPI                                 |
| NLP                  | TF-IDF + Cosine Similarity              |
| Entity Extraction    | Rule-based                              |
| AI Integration       | Gemini                                  |
| Optional AI Fallback | Groq                                    |
| RAG                  | Retrieval-Augmented Generation          |
| Data Processing      | Pandas                                  |
| Storage              | CSV                                     |
| Testing              | Pytest                                  |
| Scope                | Educational proof of concept            |

---

## 👨‍💻 Author

**Atef Ahabab**

Computer Science & Engineering
Software Development · Software Quality Assurance · AI & Cloud Technologies

- GitHub: [Atef123Ahabab](https://github.com/Atef123Ahabab)
- Project Repository: [ADiLE](https://github.com/Atef123Ahabab/ADiLE)

---

\<p align="center">   \<strong>ADiLE — Making Asset Information Accessible Through Natural Language and Verified AI.\</strong> \</p>

\<p align="center">   ⭐ If you find this project interesting, consider giving the repository a star! \</p>
