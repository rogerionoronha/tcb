## ===============================
## 📁 chatbot-rag-docker/app/main.py
## ===============================

import os
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS

from utils import create_vectorstore_from_files

# Carrega variáveis de ambiente
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATA_DIR = "data/uploads"
INDEX_PATH = "data/faiss_index"

# Garante o diretório de upload
os.makedirs(DATA_DIR, exist_ok=True)

st.set_page_config(page_title="RAG Upload Chatbot", layout="centered")
st.title("📎 Upload de Arquivos + Chatbot com RAG")

uploaded_files = st.file_uploader(
    "📄 Faça upload de arquivos .txt para a base de conhecimento",
    type=["txt"],
    accept_multiple_files=True
)

if st.button("🔄 Atualizar Base com Arquivos Enviados") and uploaded_files:
    saved_files = []

    for file in uploaded_files:
        file_path = os.path.join(DATA_DIR, file.name)
        with open(file_path, "wb") as f:
            f.write(file.read())
        saved_files.append(file_path)

    st.success(f"{len(saved_files)} arquivo(s) salvo(s). Criando vetor...")
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    vectordb = create_vectorstore_from_files(saved_files, embeddings, index_path=INDEX_PATH)

    st.success("✅ Índice atualizado com sucesso!")

if os.path.exists(os.path.join(INDEX_PATH, "index.faiss")):
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    vectordb = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)

    retriever = vectordb.as_retriever()
    qa_chain = RetrievalQA.from_chain_type(
        llm=ChatOpenAI(
            temperature=0.2,
            model_name="gpt-3.5-turbo",
            openai_api_key=OPENAI_API_KEY
        ),
        retriever=retriever,
        return_source_documents=True
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    prompt = st.chat_input("Digite sua pergunta com base nos arquivos enviados...")

    if prompt:
        st.chat_message("user").write(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.spinner("Consultando..."):
            response = qa_chain.invoke({"query": prompt})
            resposta = response["result"]
            fontes = response.get("source_documents", [])

        st.chat_message("assistant").write(resposta)
        st.session_state.messages.append({"role": "assistant", "content": resposta})

        if fontes:
            with st.expander("🔍 Fontes usadas na resposta"):
                for i, doc in enumerate(fontes):
                    st.markdown(f"**Fonte {i+1}:**")
                    st.code(doc.page_content.strip(), language="text")
else:
    st.warning("📂 Nenhum índice FAISS encontrado. Faça upload e atualize a base.")
