"""
Similarity Search Module

This module provides utilities for setting up and performing similarity searches on text.
It mainly relies on the 'langchain.embeddings' and langchain.vectorstores libraries for these operations.

The module provides the following main functionalities:
- Setting up a Chroma database for storing text embeddings.
- Performing similarity searches on the database.

Dependencies:
- langchain.embeddings: For generating text embeddings.
- langchain.vectorstores: For storing and retrieving text embeddings.

"""

import logging
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from typing import Optional, List

logging.basicConfig(level=logging.INFO)


def setup_database(embeddings: HuggingFaceEmbeddings, collection_name: str, persist_directory: str) -> Chroma:
    """
    Set up the Chroma database with the given embeddings model, collection name, and persistence directory.

    Args:
        embeddings (HuggingFaceEmbeddings): The embeddings model to use for generating text embeddings.
        collection_name (str): The name of the collection where the embeddings will be stored.
        persist_directory (str): The directory where the database will be persisted.

    Returns:
        Chroma: A Chroma database instance.
    """
    try:
        db = Chroma(collection_name=collection_name,
                    persist_directory=persist_directory,
                    embedding_function=embeddings)
        return db
    except Exception as e:
        logging.error(f"Error during database setup: {str(e)}")
        raise ValueError("Failed to setup database.") from e


def format_results(query_results: List, show_similarity: bool) -> List[str]:
    """Format the search results for improved readability."""

    results = []
    for i, doc in enumerate(query_results, 1):
        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {doc.metadata['source']}\n"
        result_str += f"Content: {doc.page_content}\n"
        if show_similarity:
            result_str += f"Similarity Score: {doc.similarity}\n"

        results.append(result_str)

    return results


def similarity_search(prompt: str, show_similarity: bool, embeddings: HuggingFaceEmbeddings, collection_name: str,
                      persist_directory: str, num_results: int) -> Optional[List[str]]:
    """
    Run a similarity search on the given query and print the results.
    Args:
        prompt (str): The query string for the similarity search.
        show_similarity (bool): Flag to determine if similarity scores should be displayed in the results.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use.
        collection_name (str): Collection name for Chroma.
        persist_directory (str): Directory where Chroma collection is persisted.
        num_results (int): Number of top similarity results to fetch.
    """
    try:
        db = setup_database(embeddings, collection_name, persist_directory)
    except ValueError as ve:
        logging.error(f"Database setup error: {str(ve)}")
        return

    try:
        query_results = db.similarity_search(prompt, k=num_results)
    except Exception as e:
        logging.error(f"Error during similarity search: {str(e)}")
        return

    if not query_results:
        logging.info(f"No results found for query: {prompt}")
        return

    results = format_results(query_results, show_similarity)
    logging.debug(f"\nSearch results for query: '{prompt}'\n")
    logging.debug('\n'.join(results))
    return results
