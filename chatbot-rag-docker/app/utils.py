## ===============================
## 📁 chatbot-rag-docker/app/utils.py
## ===============================

from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
from langchain.docstore.document import Document
import os

def create_vectorstore_from_files(file_paths, embeddings, index_path="data/faiss_index"):
    docs = []tr

    for file_path in file_paths:
        loader = TextLoader(file_path)
        docs.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    vectordb = FAISS.from_documents(chunks, embeddings)
    vectordb.save_local(index_path)
    return vectordb
