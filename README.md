# Employee Policy RAG Assistant

An AI-powered Retrieval-Augmented Generation (RAG) assistant that answers employee policy and reimbursement questions using company policy documents. The assistant retrieves relevant information from uploaded documents and generates accurate, context-aware responses without relying on external knowledge.

---

## Features

- Document ingestion from PDF files
- Automatic text chunking
- Vector embedding generation
- ChromaDB vector storage
- Hybrid Search
  - Dense Vector Search
  - BM25 Keyword Search
- Groq LLM for answer generation
- Context-grounded responses
- Multi-document retrieval
- Clean Streamlit chat interface
- Source document attribution
- Graceful handling of unknown questions

---

## Project Structure

```
Rag_Assignment/
│
├── DATA_FOLDER/
│   ├── Employee_Handbook.pdf
│   ├── Expense_Policy.pdf
│   ├── Finance_Policy.pdf
│   └── Travel_Policy.pdf
│
├── vector_store/
│
├── app.py
├── ingest.py
├── rag.py
├── config.py
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Component | Technology |
|----------|------------|
| Language | Python 3.12 |
| Framework | Streamlit |
| LLM | Groq (Llama 3.3 70B Versatile) |
| Embeddings | BAAI/bge-small-en-v1.5 |
| Vector Database | ChromaDB |
| PDF Loader | PyMuPDF |
| Dense Retrieval | Chroma Vector Search |
| Sparse Retrieval | BM25 |
| Prompt Framework | LangChain |

---

## System Architecture

```
                User Question
                      │
                      ▼
             Streamlit Interface
                      │
                      ▼
               Hybrid Retriever
             ┌────────┴────────┐
             │                 │
             ▼                 ▼
      Chroma Vector DB      BM25 Search
             │                 │
             └────────┬────────┘
                      ▼
             Retrieved Documents
                      ▼
              Prompt Construction
                      ▼
             Groq Llama 3.3 70B
                      ▼
              Context-based Answer
                      ▼
              Display to the User
```

---

## Installation

### Clone the repository

```bash
git clone <repository-url>
cd Rag_Assignment
```

---

### Create Virtual Environment

Windows

```bash
python -m venv venv
```

Activate

```bash
venv\Scripts\activate
```

---

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Configure Environment Variables

Create a `.env` file in the project root.

```
GROQ_API_KEY=your_groq_api_key
```

---

## Preparing the Knowledge Base

Place all policy PDFs inside

```
DATA_FOLDER/
```

Example

```
Employee_Handbook.pdf

Expense_Policy.pdf

Finance_Policy.pdf

Travel_Policy.pdf
```

---

## Build the Vector Database

Run

```bash
python ingest.py
```

This process will

- Load PDF documents
- Split documents into chunks
- Generate embeddings
- Store vectors in ChromaDB
- Save document chunks for BM25 retrieval

---

## Start the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Example Questions

### Expense Policy

- What expenses are reimbursable?
- What documents are required for reimbursement?
- What is the reimbursement process?

---

### Travel Policy

- What is the Business Travel Policy?
- What are the hotel allowance limits?
- What meal expenses are covered?
- Are taxi expenses reimbursable?

---

### Finance Policy

- Who approves reimbursement requests?
- How long does reimbursement processing take?

---

### Employee Handbook

- What are the working hours?
- What is the leave policy?
- What is the code of conduct?

---

## Retrieval Pipeline

### 1. Document Loading

PDF documents are loaded using PyMuPDF.

### 2. Text Chunking

Documents are split using Recursive Character Text Splitter.

### 3. Embedding Generation

Each chunk is converted into vector embeddings using

```
BAAI/bge-small-en-v1.5
```

### 4. Hybrid Retrieval

The system combines

- Semantic Search using ChromaDB
- Keyword Search using BM25

Duplicate chunks are removed before generating the final context.

### 5. Response Generation

The retrieved context is passed to Groq's Llama 3.3 model with a constrained prompt to generate grounded answers.

---

## Design Decisions

- ChromaDB chosen for lightweight local vector storage.
- BM25 added to improve keyword-based retrieval.
- Hybrid search improves recall compared to vector search alone.
- Temperature set to 0 for deterministic responses.
- Responses are restricted to retrieved document context.
- Unknown questions return an informative fallback instead of hallucinated answers.

---

## Assumptions

- Documents are machine-readable PDFs.
- Policy documents contain accurate and complete information.
- Users ask questions related to the uploaded policies.
- Groq API is available during runtime.

---

## Limitations

- OCR for scanned PDFs is not implemented.
- Metadata filtering is not included.
- Incremental indexing requires rebuilding the vector database.
- Conversation memory is not maintained between questions.
- No user authentication.

---

## Future Improvements

- OCR support for scanned PDFs
- Metadata filtering
- Cross-encoder reranking
- Query expansion
- Conversation memory
- Streaming responses
- Feedback collection
- Citation highlighting
- Multi-user support
- Docker deployment
- REST API using FastAPI

---

## Sample Output

**Question**

```
What is the Business Travel Policy?
```

**Answer**

```
Business Travel Policy allows employees to travel for approved business purposes.

- Domestic travel requires manager approval.
- International travel requires Department Head and Finance approval.
- Original receipts are required for reimbursement.

Source: Travel Policy
```

---

## Author

**Rakesh Kumar**

BCA (Data Science)

AI / Machine Learning Enthusiast

---

## License

This project was developed as part of an AI Engineer (RAG) assignment for demonstration and evaluation purposes.