import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API
from chromadb.api.models import Collection

from langchain.embeddings import HuggingFaceEmbeddings

logging.basicConfig(level=logging.INFO)


@st.cache_resource
def load_huggingface_model(model_name: str = "all-MiniLM-L6-v2") -> HuggingFaceEmbeddings:
    """Load and return the HuggingFace Embeddings model."""
    try:
        logging.info("Loading HuggingFace model...")
        model = HuggingFaceEmbeddings(model_name=model_name)
        logging.info("HuggingFace model loaded successfully.")
        return model
    except Exception as e:
        st.error(f"Error loading the model: {str(e)}")


@st.cache_resource
def get_or_create_index_collection(_client: API, collection_name: str = "index") -> Collection:
    """Load or create the Index collection.

    Args:
        _client (API): The API client.
        collection_name (str): The name of the collection.

    Returns:
        Collection: The Index collection."""
    if _client is None or not isinstance(_client, API):
        raise ValueError("_client must be an instance of API")
    logging.info(f"Executing get_or_create_index_collection for collection: {collection_name}")
    try:
        return _client.get_or_create_collection(name=collection_name)
    except Exception as e:
        st.error(f"Error occurred while getting or creating the collection: {e}")
        return None


@st.cache_resource
def load_chroma_client() -> API:
    """Load the Chroma API client."""
    host = os.getenv("CHROMA_HOST", "chroma")
    port = os.getenv("CHROMA_PORT", "8000")
    try:
        return chromadb.HttpClient(host=host, port=port)
    except Exception as e:
        logging.error(f"Failed to connect to Chroma API: {e}")
        raise
