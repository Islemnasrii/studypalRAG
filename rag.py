import os
import shutil
from typing import List

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document

from config import (
    EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP,
    TOP_K, VECTORSTORE_DIR,
)
 

def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=EMBEDDING_MODEL)


def _load_file(path: str) -> List[Document]:
    """Load a PDF or TXT, safely skipping empty pages."""
    try:
        if path.lower().endswith(".pdf"):
            docs = PyPDFLoader(path).load()
        else:
            docs = TextLoader(path, encoding="utf-8").load()
            
        # Filter out pages with no text (e.g. scanned images)
        valid_docs = [d for d in docs if d.page_content and d.page_content.strip()]
        
        if not valid_docs:
            print(f"⚠️ Warning: No extractable text found in {os.path.basename(path)}")
            
        return valid_docs
    except Exception as e:
        print(f"❌ Failed to read {os.path.basename(path)}: {e}")
        return []


def build_vectorstore(pdf_files: list, persist_dir: str = VECTORSTORE_DIR) -> FAISS:
    """Ingest uploaded PDFs/text files → chunk → embed → FAISS index."""
    docs: List[Document] = []
    tmp_dir = "._tmp_upload"
    os.makedirs(tmp_dir, exist_ok=True)

    for f in pdf_files:
        tmp_path = os.path.join(tmp_dir, f.name)
        with open(tmp_path, "wb") as out:
            out.write(f.getvalue())
        
        loaded = _load_file(tmp_path)
        docs.extend(loaded)

    if not docs:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise ValueError(
            "Could not extract any text from the uploaded files. "
            "Are they scanned images (no text layer)? Try uploading a different PDF."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    
    if not chunks:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise ValueError("Text was found, but it was too short to create chunks.")

    # Tag each chunk with its source file + page so the tutor can cite it
    for c in chunks:
        src = os.path.basename(c.metadata.get("source", "document"))
        page = c.metadata.get("page")
        c.metadata["citation"] = f"{src}, p.{page + 1}" if page is not None else src

    vectordb = FAISS.from_documents(chunks, get_embeddings())

    if os.path.exists(persist_dir):
        shutil.rmtree(persist_dir)
    vectordb.save_local(persist_dir)
    
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return vectordb


def load_vectorstore(persist_dir: str = VECTORSTORE_DIR):
    """Load the FAISS index from disk, or return None if it doesn't exist."""
    if not os.path.exists(persist_dir):
        return None
    return FAISS.load_local(
        persist_dir, get_embeddings(), allow_dangerous_deserialization=True
    )


def retrieve_context(vectordb, query: str, k: int = TOP_K) -> tuple[str, list[str]]:

    if vectordb is None:
        return "", []

    results = vectordb.similarity_search_with_score(query, k=k)

    results = [(doc, score) for doc, score in results if score < 1.2]

    if not results:
        return "", []

    blocks, citations = [], []
    for i, (doc, _score) in enumerate(results, 1):
        citation = doc.metadata.get("citation", f"chunk {i}")
        citations.append(citation)
        blocks.append(f"[Source {i} — {citation}]\n{doc.page_content.strip()}")
        
    return "\n\n---\n\n".join(blocks), citations