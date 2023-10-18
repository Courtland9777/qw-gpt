import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API
from chromadb.api.models import Collection

logging.basicConfig(level=logging.INFO)


@st.cache_resource
def load_chroma_client() -> API:
    """
    Load the Chroma API client.

    Retrieves the values of the `CHROMA_HOST` and `CHROMA_PORT` environment variables, which specify the host and
    port of the Chroma API. Attempts to create an instance of the `chromadb.HttpClient` class using the retrieved
    host and port values. If the creation of the client instance is successful, it is returned as the output of the
    function. If an exception occurs during the creation of the client instance, an error message is logged and the
    exception is raised.

    Returns:
        An instance of the `chromadb.HttpClient` class, representing the Chroma API client.
    """
    host = os.getenv("CHROMA_HOST", "chroma")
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
        Collection: The Index collection.
    """
    if not isinstance(collection_name, str) or not collection_name.strip():
        raise ValueError("Invalid collection_name. It must be a non-empty string.")

    client: API = load_chroma_client()
    logging.debug(f"Executing get_or_create_index_collection for collection: {collection_name}")

    try:
        return client.get_or_create_collection(name=collection_name)
    except Exception as e:
        logging.exception(f"Error occurred while getting or creating the collection: {e}")
        raise
