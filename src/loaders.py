import streamlit as st
import chromadb
from chromadb import API
from chromadb.api.models import Collection
from langchain.embeddings import HuggingFaceEmbeddings


@st.cache_resource
def load_model() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


@st.cache_resource
def load_chroma_collection(_client: API) -> Collection:
    return _client.get_or_create_collection(name="index")


@st.cache_resource
def load_chroma_client() -> API:
    return chromadb.HttpClient(host="chroma", port="8000")


if __name__ == '__main__':
    pass
