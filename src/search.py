import chromadb
from chromadb.utils import embedding_functions


def semantic_search(query, n_results=5, filters=None):
    # Connect to existing ChromaDB
    client = chromadb.PersistentClient(path="chroma_db")

    # Same embedding model (IMPORTANT)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    # Load collection
    collection = client.get_collection(
        name="pharma_insights",
        embedding_function=ef
    )

    # Convert filters to Chroma format
    where_clause = filters if filters else None

    # Perform search
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where_clause
    )

    # Format results
    output = []

    if results and results["ids"]:
        for i in range(len(results["ids"][0])):
            metadata = results["metadatas"][0][i]
            text = results["documents"][0][i]
            score = results["distances"][0][i]

            output.append({
                "text": text,
                "score": round(score, 3),

                "drug_inn": metadata.get("drug_inn"),
                "brand": metadata.get("brand"),
                "moa": metadata.get("moa"),
                "indication": metadata.get("indication"),
                "phase": metadata.get("phase"),
                "sentiment": metadata.get("sentiment"),
                "insight_type": metadata.get("insight_type"),
                "source_name": metadata.get("source_name"),
                "company": metadata.get("company"),
                "source_type": metadata.get("source_type"),
                "date": metadata.get("date"),
            })

    return output