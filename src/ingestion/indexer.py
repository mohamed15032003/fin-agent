"""
Pipeline d'ingestion complet : PDF -> texte -> chunks -> embeddings -> ChromaDB.

Usage:
    python -m src.ingestion.indexer
"""

import glob
import os

import chromadb

from src.ingestion.chunker import chunk_pages
from src.ingestion.pdf_parser import extract_text_by_page

# Même modèle, même collection et même dossier que le retriever (une seule source
# de vérité) : modèle configurable via la variable d'environnement EMBEDDING_MODEL.
from src.rag.retriever import COLLECTION_NAME, EMBEDDING_MODEL, PERSIST_DIR, get_embedding_fn

RAW_DIR = os.path.join("data", "raw")


def build_index() -> None:
    client = chromadb.PersistentClient(path=PERSIST_DIR)
    collection = client.get_or_create_collection(
        COLLECTION_NAME, embedding_function=get_embedding_fn()
    )

    pdf_paths = glob.glob(os.path.join(RAW_DIR, "*.pdf"))
    if not pdf_paths:
        print(f"Aucun PDF trouvé dans {RAW_DIR}. Lance d'abord download_samples.py.")
        return

    doc_id = 0
    for pdf_path in pdf_paths:
        print(f"Traitement: {pdf_path} (modèle {EMBEDDING_MODEL}, collection {COLLECTION_NAME})")
        pages = extract_text_by_page(pdf_path)
        chunks = chunk_pages(pages, source=os.path.basename(pdf_path))

        ids = [f"doc_{doc_id + i}" for i in range(len(chunks))]
        documents = [c["text"] for c in chunks]
        metadatas = [{"source": c["source"], "page": c["page"]} for c in chunks]

        collection.add(ids=ids, documents=documents, metadatas=metadatas)
        doc_id += len(chunks)
        print(f"  -> {len(chunks)} chunks indexés")

    print(f"\nIndex construit dans {PERSIST_DIR} ({doc_id} chunks au total).")


if __name__ == "__main__":
    build_index()
