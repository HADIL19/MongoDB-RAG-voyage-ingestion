import os
import time
from pymongo import MongoClient
from langchain_voyageai import VoyageAIEmbeddings
from langchain_mongodb import MongoDBAtlasVectorSearch 
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
import voyageai  # Required to catch the specific RateLimitError

load_dotenv()

# 1. Setup MongoDB Connection
client = MongoClient(os.getenv("MONGODB_URI"))
dbName = "book_mongodb_chunks"
collectionName = "chunked_data"
collection = client[dbName][collectionName]

# 2. Load and Clean PDF
loader = PyPDFLoader(r".\sample_files\mongodb.pdf")
pages = loader.load()
# Filter pages with low text density
cleaned_pages = [p for p in pages if len(p.page_content.split(" ")) > 20]

# 3. Split Documents
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=150)
split_docs = text_splitter.split_documents(cleaned_pages)
print(f"✅ Loaded {len(cleaned_pages)} pages. Split into {len(split_docs)} chunks.")

# 4. Initialize Embeddings
embeddings = VoyageAIEmbeddings(
    voyage_api_key=os.getenv("VOYAGE_API_KEY"), 
    model="voyage-3.5-lite"
)

print("🚀 Starting robust upload (Handling 3 RPM / 10K TPM limits)...")

# 5. Initialize Vector Store with first chunk
vectorStore = MongoDBAtlasVectorSearch.from_documents(
    [split_docs[0]], embeddings, collection=collection, index_name="vector_index"
)

# 6. Loop through remaining chunks one by one for maximum safety
for i in range(1, len(split_docs)):
    success = False
    while not success:
        try:
            vectorStore.add_documents([split_docs[i]])
            print(f"📤 Uploaded {i+1}/{len(split_docs)} chunks...")
            success = True
            # Mandatory sleep to stay under 3 requests per minute
            time.sleep(22) 
        except voyageai.error.RateLimitError:
            # Catch the specific error you encountered
            print(f"⚠️ Rate limit hit at chunk {i+1}. Cooling down for 60s...")
            time.sleep(60)
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            raise e

print("✨ All data successfully uploaded to MongoDB Atlas!")