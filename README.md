# 📚 MongoDB Atlas RAG: Data Ingestion & Engineering

This project demonstrates a production-ready pipeline for preparing PDF data for a **Retrieval-Augmented Generation (RAG)** system. It automates the process of cleaning text, chunking data, and storing vectorized content in **MongoDB Atlas** while navigating the strict API limits of free-tier AI services.



## 🧠 What I Learned (Engineering Takeaways)

Building this project provided deep insights into the "Data Engineering" side of AI:

* **Handling Rate Limits (The Hard Way):** I learned how to manage strict API quotas (3 RPM / 10K TPM) by implementing **exponential backoff** and custom retry logic using `voyageai.error.RateLimitError`.
* **Vector Database Management:** Setting up **MongoDB Atlas Vector Search**, configuring dimensions (1024 for `voyage-3.5-lite`), and understanding similarity metrics like Cosine Similarity.
* **Data Sanitization:** The importance of filtering "noise" (thin pages with < 20 words) to prevent low-quality data from polluting the vector space.
* **Environment Security:** Managing sensitive API keys using `.env` and `python-dotenv` to keep credentials out of version control.
* **Chunking Strategy:** Balancing `chunk_size` and `chunk_overlap` to maintain context across split documents.

---

## 🛠️ Tech Stack
* **Database:** MongoDB Atlas (Vector Search)
* **Orchestration:** LangChain
* **Embeddings:** Voyage AI (`voyage-3.5-lite`)
* **PDF Parsing:** PyPDF
* **Language:** Python 3.10+

---

## 🚀 Setup & Usage

### 1. Installation
```bash
pip install langchain langchain_voyageai langchain_mongodb pymongo pypdf python-dotenv voyageai
```

### 2. Configuration
Create a `.env` file in the root directory:
```text
MONGODB_URI=your_atlas_connection_string
VOYAGE_API_KEY=your_voyageai_api_key
```

### 3. Run Ingestion
```bash
python load_data.py
```

---

## 🔍 How the Pipeline Works

1.  **PDF Loading:** `PyPDFLoader` ingests the raw document.
2.  **Cleaning:** A custom loop filters out headers, footers, or empty pages based on word count.
3.  **Chunking:** `RecursiveCharacterTextSplitter` segments text into 500-character pieces with a 150-character overlap.
4.  **Robust Vectorization:**
    * The script processes chunks **one-by-one**.
    * A **25-second sleep** is enforced between requests.
    * A `while` loop catches rate limit errors and pauses for 60 seconds to reset the quota.
5.  **Storage:** Final vectors are synced to the `book_mongodb_chunks` database.



---

## ⚙️ Atlas Vector Index Configuration
To enable semantic search, the following index must be created in the MongoDB Atlas UI:

```json
{
  "fields": [
    {
      "numDimensions": 1024,
      "path": "embedding",
      "similarity": "cosine",
      "type": "vector"
    }
  ]
}
