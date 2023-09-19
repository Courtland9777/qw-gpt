import os
import logging

import streamlit as st
import chromadb
from chromadb.api import API

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma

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
def load_chroma_client() -> API:
    """Load the Chroma API client."""
    host = os.getenv("CHROMA_HOST", "chroma")
    port = os.getenv("CHROMA_PORT", "8000")
    try:
        return chromadb.HttpClient(host=host, port=port)
    except Exception as e:
        logging.error(f"Failed to connect to Chroma API: {e}")
        raise


@st.cache_resource
def load_chroma_db(_chroma_client: API, collection_name: str, _embeddings: HuggingFaceEmbeddings) -> Chroma:
    """
    Load a Chroma database.

    Parameters:
    - chroma_client (API): The Chroma client to connect to the database.
    - collection_name (str): The name of the collection in the database.
    - embeddings (HuggingFaceEmbeddings): The embedding function to use.

    Returns:
    - Chroma: The loaded Chroma database.
    """
    try:
        # Load Chroma database
        logging.debug({
            "message": "Starting to load Chroma database",
            "collection_name": collection_name
        })

        chroma_db = Chroma(client=_chroma_client, collection_name=collection_name, embedding_function=_embeddings)

        logging.debug({
            "message": "Successfully loaded Chroma database",
            "collection_name": collection_name
        })

        return chroma_db

    except (TypeError, ValueError) as e:
        logging.exception("An error occurred while loading the Chroma database: %s", str(e))
        raise

    except Exception as e:
        logging.error("An error occurred while loading the Chroma database: %s", str(e), exc_info=True)
        raise
