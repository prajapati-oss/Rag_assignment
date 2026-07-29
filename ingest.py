# import os
# from pathlib import Path

# from langchain_chroma import Chroma
# from langchain_community.document_loaders import PyMuPDFLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_huggingface import HuggingFaceEmbeddings
# import pickle
# from config import (
#     DATA_FOLDER,
#     CHROMA_DB,
#     EMBEDDING_MODEL,
#     CHUNK_SIZE,
#     CHUNK_OVERLAP,
# )


# def load_documents():
#     """
#     Load all PDF files from the data folder.
#     """

#     documents = []

#     pdf_files = Path(DATA_FOLDER).glob("*.pdf")

#     for pdf in pdf_files:
#         print(f"Loading {pdf.name}")

#         loader = PyMuPDFLoader(str(pdf))
#         pages = loader.load()

#         for page in pages:
#             page.metadata["document"] = pdf.stem

#         documents.extend(pages)

#     return documents


# def split_documents(documents):
#     """
#     Split documents into smaller chunks.
#     """

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=CHUNK_SIZE,
#         chunk_overlap=CHUNK_OVERLAP,
#         separators=["\n\n", "\n", ".", " ", ""],
#     )

#     chunks = splitter.split_documents(documents)

#     print(f"Created {len(chunks)} chunks")

#     return chunks



# def create_vector_store(chunks):
#     """
#     Generate embeddings and save them to ChromaDB.
#     """

#     embeddings = HuggingFaceEmbeddings(
#         model_name=EMBEDDING_MODEL
#     )

#     vector_db = Chroma.from_documents(
#         documents=chunks,
#         embedding=embeddings,
#         persist_directory=CHROMA_DB,
#     )

#     print("Vector database created successfully.")

#     return vector_db

# def main():

#     print("-" * 50)
#     print("Starting document ingestion...")
#     print("-" * 50)

#     documents = load_documents()

#     chunks = split_documents(documents)



#     chunk_file = os.path.join(CHROMA_DB, "chunks.pkl")

#     os.makedirs(CHROMA_DB, exist_ok=True)
    
#     with open(chunk_file, "wb") as f:
#         pickle.dump(chunks, f)
    
#     print(f"Chunks saved to: {os.path.abspath(chunk_file)}")
#     print(f"Chunks file exists: {os.path.exists(chunk_file)}")

#     create_vector_store(chunks)

#     print("-" * 50)
#     print("Ingestion completed successfully.")
#     print("-" * 50)

import os
import pickle
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings

from config import (
    DATA_FOLDER,
    CHROMA_DB,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


def load_documents():
    """Load all PDF documents."""

    documents = []

    data_path = Path(DATA_FOLDER)

    pdf_files = list(data_path.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found inside '{DATA_FOLDER}'."
        )

    for pdf in pdf_files:

        print(f"Loading: {pdf.name}")

        loader = PyMuPDFLoader(str(pdf))
        pages = loader.load()

        for page in pages:
            page.metadata["document"] = pdf.stem

        documents.extend(pages)

    print(f"\nLoaded {len(documents)} pages")

    return documents


def split_documents(documents):
    """Split documents into chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    return chunks


def save_chunks(chunks):
    """Save chunks for BM25 search."""

    os.makedirs(CHROMA_DB, exist_ok=True)

    chunk_path = os.path.join(CHROMA_DB, "chunks.pkl")

    with open(chunk_path, "wb") as file:
        pickle.dump(chunks, file)

    print("Saved chunks.pkl")


def create_vector_store(chunks):
    """Create Chroma vector database."""

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    if os.path.exists(CHROMA_DB):
        print("Updating vector database...")

    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB,
    )

    print("Vector database created successfully.")


def main():

    print("=" * 60)
    print("Starting Document Ingestion")
    print("=" * 60)

    documents = load_documents()

    chunks = split_documents(documents)
    for chunk in chunks:
      print("=" * 60)
      print(chunk.page_content)

    save_chunks(chunks)

    create_vector_store(chunks)

    print("=" * 60)
    print("Document ingestion completed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    main()