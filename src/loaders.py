import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API
from chromadb.api.models import Collection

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
        collection_name (str): The name of the collection.

    Returns:
        Collection: The Index collection."""
    if not collection_name or type(collection_name) is not str:
        raise ValueError("Invalid collection_name. It must be a non-empty string.")
    client: API = load_chroma_client()
    logging.debug(f"Executing get_or_create_index_collection for collection: {collection_name}")
    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception as e:
        st.exception(f"Error occurred while getting or creating the collection: {e}")
        return None
