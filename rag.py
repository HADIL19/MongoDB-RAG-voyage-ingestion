from langchain_mongodb import MongoDBAtlasVectorSearch
from langchain_voyageai import VoyageAIEmbeddings
import os
from dotenv import load_dotenv # 1. Import dotenv

# 2. Load the environment variables from your .env file
load_dotenv() 

# 3. Setup Connection Details
dbName = "book_mongodb_chunks"
collectionName = "chunked_data"
index = "vector_index"

# 4. Initialize the Vector Store
# os.getenv will now correctly find the keys from your .env file
vectorStore = MongoDBAtlasVectorSearch.from_connection_string(
    os.getenv("MONGODB_URI"),
    f"{dbName}.{collectionName}",
    VoyageAIEmbeddings(
        voyage_api_key=os.getenv("VOYAGE_API_KEY"), 
        model="voyage-3.5-lite"
    ),
    index_name=index,
)

def query_data(query):
    # 5. Setup the retriever 
    retriever = vectorStore.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 3
        },
    )

    print(f"\n🔍 Searching for: {query}")
    results = retriever.invoke(query)
    
    # 6. Print results clearly
    if not results:
        print("❌ No results found. Check if your Atlas Vector Index is finished building.")
    for i, doc in enumerate(results):
        print(f"\n--- Result {i+1} ---")
        print(doc.page_content)

# Run the query
query_data("When did MongoDB begin supporting multi-document transactions?")