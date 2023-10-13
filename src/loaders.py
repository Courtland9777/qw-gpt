import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API
from chromadb.api.models import Collection

logging.basicConfig(level=logging.INFO)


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
