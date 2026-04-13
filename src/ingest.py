import pandas as pd
import chromadb
from chromadb.utils import embedding_functions


def load_and_ingest(excel_path="data/pharma_insights.xlsx"):
    # Load Excel
    df = pd.read_excel(excel_path, sheet_name="pharma_insights", dtype=str)

    # Clean data
    df = df.dropna(subset=["id", "text"])
    df["year"] = pd.to_numeric(df["year"], errors="coerce").fillna(0).astype(int)

    # Create ChromaDB client (LOCAL FOLDER, not Excel path)
    client = chromadb.PersistentClient(path="chroma_db")

    # Embedding functell me how tion
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    # Create / get collection
    collection = client.get_or_create_collection(
        name="pharma_insights",
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )

    # Prepare data
    documents, metadatas, ids = [], [], []

    for _, row in df.iterrows():
        documents.append(row["text"])
        ids.append(str(row["id"]))

        metadatas.append({
            "drug_inn": row.get("drug_inn","NA"),
            "brand": row.get("brand"),
            "moa": row.get("moa"),
            "target": row.get("target"),
            "indication": row.get("indication"),
            "phase": row.get("phase"),
            "line_of_therapy": row.get("line_of_therapy"),
            "company": row.get("company"),
            "insight_type": row.get("insight_type"),
            "sentiment": row.get("sentiment"),
            "source_type": row.get("source_type"),
            "source_name": row.get("source_name"),
            "date": row.get("date"),
            "year": int(row["year"]),
        })

    # Insert into DB
    collection.upsert(documents=documents, metadatas=metadatas, ids=ids)

    print(f"Ingested {len(documents)} records into ChromaDB.")


# Run directly
if __name__ == "__main__":
    load_and_ingest()