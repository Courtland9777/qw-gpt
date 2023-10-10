import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API
from chromadb.api.models import Collection

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

logging.basicConfig(level=logging.INFO)


@st.cache_resource
def load_recursive_text_splitter(chunk_size: int = 500, chunk_overlap: int = 50) -> RecursiveCharacterTextSplitter:
    """
    Load a RecursiveCharacterTextSplitter object.

    Parameters:
        chunk_size (int): The size of each chunk in characters.
        chunk_overlap (int): The overlap between consecutive chunks in characters.

    Returns:
        RecursiveCharacterTextSplitter: The loaded RecursiveCharacterTextSplitter object.
    """
    # Validate input parameters
    if not isinstance(chunk_size, int) or not isinstance(chunk_overlap, int):
        raise ValueError("chunk_size and chunk_overlap must be positive integers.")
    if chunk_size <= 0 or chunk_overlap <= 0:
        raise ValueError("chunk_size and chunk_overlap must be positive integers.")
    if chunk_size <= chunk_overlap:
        raise ValueError("chunk_size must be greater than chunk_overlap.")
    
    return RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)


@st.cache_resource
def load_huggingface_model(model_name: str = "all-MiniLM-L6-v2") -> HuggingFaceEmbeddings:
    """Load and return the HuggingFace Embeddings model."""
    try:
        logging.info("Loading HuggingFace model...")
        model = HuggingFaceEmbeddings(model_name=model_name)
        logging.info("HuggingFace model loaded successfully.")
        return model
    except Exception as e:
        raise Exception(f"Error loading the model: {str(e)}")


@st.cache_resource
def load_chroma_client() -> API:
    """Load the Chroma API client."""
    host = os.getenv("CHROMA_HOST", "localhost")
    port = os.getenv("CHROMA_PORT", "8000")
    try:
        return chromadb.HttpClient(host=host, port=port)
    except Exception as e:
        logging.error(f"Failed to connect to Chroma API: {e}")
        raise


@st.cache_resource
def get_or_create_index_collection(collection_name: str = "index") -> Collection:
    """Load or create the Index collection.

    Args:
        #client (API): The API client.
        collection_name (str): The name of the collection.

    Returns:
        Collection: The Index collection."""
    client: API = load_chroma_client()
    if client is None or not isinstance(client, API):
        raise ValueError("_client must be an instance of API")
    logging.info(f"Executing get_or_create_index_collection for collection: {collection_name}")
    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception as e:
        st.error(f"Error occurred while getting or creating the collection: {e}")
        return None
