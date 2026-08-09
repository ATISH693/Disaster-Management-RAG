# 🚨 Disaster Management RAG Assistant

A **topic-aware, grounded Retrieval-Augmented Generation (RAG) system** for answering disaster-management queries using authoritative disaster-management guidelines.

The system combines **LLM-based intent/topic classification, topic-filtered vector retrieval, semantic reranking, conversational memory, and grounded response generation** to reduce irrelevant retrieval and hallucination.

It is built with **Python, LangChain, ChromaDB, Sentence Transformers, Groq-hosted Llama models, Streamlit, and Docker**.

---

## 📌 Project Overview

General-purpose LLMs can provide fluent answers but may generate unsupported or hallucinated information when answering domain-specific questions.

This project addresses that problem by restricting responses to information retrieved from a curated disaster-management knowledge base.

The system:

1. Analyzes the user's query.
2. Determines the **intent and disaster-management topic**.
3. Retrieves documents only from the relevant topic.
4. Performs semantic reranking of retrieved documents.
5. Passes the highest-ranked context to the LLM.
6. Generates a grounded answer with relevant section/document references.
7. Maintains conversational history for follow-up questions.

If the required information is not available in the knowledge base, the system is instructed not to fabricate an answer.

---

# 🏗️ System Architecture

```text
                         ┌─────────────────┐
                         │   User Query    │
                         └────────┬────────┘
                                  │
                                  ▼
                     ┌────────────────────────┐
                     │ Intent + Topic         │
                     │ Classification         │
                     │                        │
                     │ Llama 3.1 8B          │
                     └───────────┬────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
              Retrieve Docs              Follow-up /
                    │                     Greeting /
                    │                     Unsupported
                    ▼
          ┌──────────────────────┐
          │ Topic-based Filter   │
          │                      │
          │ ChromaDB             │
          └──────────┬───────────┘
                     │
                     ▼
              Top 5 Documents
                     │
                     ▼
          ┌──────────────────────┐
          │ Semantic Reranking   │
          │                      │
          │ MS-MARCO MiniLM     │
          └──────────┬───────────┘
                     │
                     ▼
              Top 3 Documents
                     │
                     ▼
          ┌──────────────────────┐
          │ Context + Query      │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │ Answer Generation    │
          │                      │
          │ Llama 3.3 70B       │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │ Grounded Response    │
          │ + Section References │
          └──────────────────────┘
```

---

# ✨ Key Features

### 🧠 Intent & Topic Classification

A dedicated LLM-based classification stage identifies:

* User intent
* Disaster-management topic

Supported topics include:

* Flood
* Cyclone
* Heatwave
* Shelter Management
* Risk Communication
* District Incident Response
* Unsupported queries

Separating classification from answer generation allows the system to route queries before performing retrieval.

---

### 🎯 Topic-Aware Retrieval

Instead of searching the entire knowledge base for every query, the system first determines the relevant topic and restricts retrieval to the corresponding document set.

For example:

```text
User Query
    ↓
Topic = Cyclone
    ↓
CYCLONE-SOP-2025
    ↓
Vector Search
```

This reduces irrelevant retrieval and helps the generator receive more domain-specific context.

---

### 🔎 Vector Similarity Search

Documents are embedded using:

**BAAI/bge-small-en-v1.5**

The embeddings are stored in **ChromaDB** and queried using semantic similarity.

The retriever initially selects the **top 5 candidate documents**.

---

### 📊 Semantic Reranking

The initial retrieval results are reranked using:

**cross-encoder/ms-marco-MiniLM-L-6-v2**

The reranker evaluates query-document relevance more precisely than vector similarity alone.

Pipeline:

```text
Query
  ↓
ChromaDB
  ↓
Top 5 candidates
  ↓
MS-MARCO Cross Encoder
  ↓
Top 3 documents
```

Only the highest-ranked documents are passed to the final LLM.

---

### 🤖 Grounded Answer Generation

The final response is generated using:

**Llama 3.3 70B**

The generation prompt is designed to:

* Use retrieved context as the factual source.
* Avoid unsupported information.
* Avoid relying on general knowledge.
* Provide relevant document/section references.
* Clearly indicate when information cannot be found in the provided documents.

This makes the system more suitable for knowledge-grounded domain-specific question answering.

---

### 💬 Conversational Memory

The chatbot maintains conversation history using LangChain's `InMemoryChatMessageHistory`.

This enables follow-up questions such as:

```text
User:
What should a cyclone shelter contain?

Assistant:
...

User:
What about emergency medical supplies?

Assistant:
...
```

The application also supports multiple conversations through the Streamlit interface.

---

# 💡 Design Decisions

### Why topic classification?

Searching the entire knowledge base can return semantically similar but contextually incorrect documents.

Topic classification provides an additional retrieval constraint.

### Why reranking?

Vector similarity provides an efficient first-stage retrieval mechanism, while the cross-encoder provides a more precise query-document relevance score.

This creates a two-stage retrieval pipeline:

```text
Fast Retrieval → Precise Reranking
```

### Why separate LLMs?

The smaller Llama 3.1 8B model handles classification/routing, while the larger Llama 3.3 70B model handles final answer generation.

This separates:

```text
Routing
   ↓
Retrieval
   ↓
Generation
```

rather than using the largest model for every stage.

### Why grounded generation?

The application is intended for domain-specific disaster-management information. Restricting generation to retrieved knowledge-base content helps reduce unsupported answers.


---

# 📚 Knowledge Base

The knowledge base contains structured disaster-management guidelines represented as Markdown documents.

Documents contain metadata such as:

* Document ID
* Title
* Section name
* File name
* Department
* Last updated date
* Source type
* Intended user

The documents are divided into meaningful sections before embedding.

### Document Processing Pipeline

```text
Markdown Documents
        ↓
Document Loading
        ↓
Document ID Extraction
        ↓
Markdown Header Splitting
        ↓
Metadata Enrichment
        ↓
Embeddings
        ↓
ChromaDB
```

The project uses `MarkdownHeaderTextSplitter` to preserve the semantic structure of the source documents.

---

# 🧩 Metadata-Based Retrieval

Each chunk contains metadata that enables targeted retrieval.

Example:

```text
document_id
section_name
file_name
department
last_updated
source_type
intended_user
```

The topic classifier can therefore route a query to the appropriate document collection before similarity search is performed.

---

# 🛡️ Hallucination Control

The system is explicitly designed to avoid generating unsupported information.

The final LLM is instructed to:

```text
Use the retrieved context as the primary factual source.

Do not introduce facts that are not supported by the retrieved documents.

If the required information is not present in the provided context,
state that the information could not be found.
```

This is particularly important for disaster-management information where unsupported recommendations can be problematic.

---

# 🧪 Evaluation

The system was evaluated using a manually constructed dataset of **20 questions** covering the supported disaster-management topics.

The evaluation considered both the retrieval/generation pipeline and the classification stage.

## Evaluation Dataset

Each evaluation sample contains information such as:

* User question
* Expected topic
* Whether the answer exists in the documents
* Relevant document
* Generated answer
* Evaluation outcome

The evaluation specifically tested whether the system could retrieve the correct knowledge-base information and generate answers grounded in that information.

---

## 📊 Evaluation Results

> **Replace the values below with the final numbers from the evaluation notebook/results.**

| Metric                        |  Result |
| ----------------------------- | ------: |
| Evaluation Questions          |  **20** |
| Answer Correctness            | **XX%** |
| Hallucination Rate            | **XX%** |
| Topic Classification Accuracy | **XX%** |
| Retrieval Success Rate        | **XX%** |

### Evaluation observations

The evaluation highlighted an important property of the architecture:

**Topic classification is a critical upstream component.**

If the query is incorrectly classified, the topic-specific retrieval stage may search the wrong document collection, causing the downstream answer to be incorrect even when the correct information exists in the knowledge base.

This motivated the use of a dedicated classification stage and topic-specific retrieval rather than performing unrestricted vector search across all documents.

---

# 🛠️ Technology Stack

| Component            | Technology                           |
| -------------------- | ------------------------------------ |
| Programming Language | Python                               |
| UI                   | Streamlit                            |
| LLM Framework        | LangChain                            |
| Vector Database      | ChromaDB                             |
| Embedding Model      | BAAI/bge-small-en-v1.5               |
| Reranker             | MS-MARCO MiniLM-L-6-v2               |
| Classification LLM   | Llama 3.1 8B                         |
| Generation LLM       | Llama 3.3 70B                        |
| LLM Provider         | Groq                                 |
| Conversation Memory  | LangChain InMemoryChatMessageHistory |
| Containerization     | Docker                               |
| Validation           | Pydantic                             |

---

# 🐳 Docker Deployment

The application is containerized using Docker.

The Docker image:

1. Uses Python 3.12.
2. Installs project dependencies.
3. Executes `download_models.py`.
4. Downloads the embedding and reranking models into the container.
5. Copies the application source code.
6. Starts the Streamlit application.

### Build the Docker Image

```bash
docker build -t disaster-rag .
```

### Run the Container

```bash
docker run --name disaster-rag-app -p 8501:8501 disaster-rag
```

The application will then be available at:

```text
http://localhost:8501
```

### Docker Architecture

```text
Docker Build
     │
     ├── Python 3.12
     │
     ├── Install Dependencies
     │
     ├── Download BGE Embedding Model
     │
     ├── Download MS-MARCO Reranker
     │
     └── Copy Application
             │
             ▼
       Streamlit Container
             │
             ▼
        Port 8501
```

Local model files are excluded from Git and Docker build context. The models are downloaded during the Docker image build instead.

---

# 🖥️ Application Workflow

A typical query follows this pipeline:

```text
"What should a cyclone shelter contain?"
                  │
                  ▼
          Intent + Topic LLM
                  │
                  ▼
          Topic = cyclone
                  │
                  ▼
       Filter cyclone documents
                  │
                  ▼
         ChromaDB similarity search
                  │
                  ▼
            Top 5 documents
                  │
                  ▼
       MS-MARCO Cross Encoder
                  │
                  ▼
            Top 3 documents
                  │
                  ▼
             Llama 3.3 70B
                  │
                  ▼
        Grounded final response
                  │
                  ▼
        Section/document citation
```

---
# 📈 Future Improvements

Potential improvements include:

* More extensive evaluation datasets.
* Automated retrieval evaluation using metrics such as Recall@K and MRR.
* Automated answer faithfulness evaluation.
* Better handling of ambiguous/multi-topic questions.
* Persistent conversation storage.
* Authentication and access control.
* Production vector database deployment.
* Cloud deployment with automated CI/CD.
* Monitoring and logging for production usage.
* Improved evaluation of topic-classification failures.

---

## 👨‍💻 Author

**Atish Sawant**

Built as an end-to-end project exploring **Retrieval-Augmented Generation, LLM orchestration, semantic retrieval, reranking, evaluation, and deployment**.

---

## ⭐ Project Links

* **GitHub:** https://github.com/ATISH693/Disaster-Management-RAG
* **Live Demo:** *Coming soon*
