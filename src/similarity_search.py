import logging
from typing import Optional, List, Tuple

from chromadb.api import API
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from langchain.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)


def format_results_without_score(query_results: list[Document]) -> List[str]:
    """Format the search results for improved readability."""

    results = []
    for i, doc in enumerate(query_results, 1):
        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {doc.metadata['source']}\n"
        result_str += f"Content: {doc.page_content}\n"

        results.append(result_str)

    return results


def format_results_with_score(query_results: List[Tuple[Document, float]]) -> List[str]:
    """Format the search results for improved readability."""

    results = []
    for i, (doc, score) in enumerate(query_results, 1):
        result_str = f"===== Result {i} =====\n"
        result_str += f"Source: {doc.metadata['source']}\n"
        result_str += f"Content: {doc.page_content}\n\n"
        result_str += f"Similarity Score: {score}\n"

        results.append(result_str)

    return results


def similarity_search(prompt: str, show_similarity: bool, num_results: int, chroma_client: API, collection_name: str,
                      embeddings: HuggingFaceEmbeddings) \
        -> Optional[List[str]]:
    """
    Run a similarity search using a given query and retrieve the results.

    Args:
        prompt (str): The query string for the similarity search.
        show_similarity (bool): Flag to determine whether to display similarity scores in the results.
        num_results (int): Number of top similarity results to fetch.
        chroma_client (API): The Chroma database client.
        collection_name (str): The name of the collection in the Chroma database.
        embeddings (HuggingFaceEmbeddings): The embeddings model to use for similarity calculation.

    Returns:
        Optional[List[str]]: A list of top matching results as strings, or None if no results are found.
    """

    try:
        db = Chroma(client=chroma_client, collection_name=collection_name, embedding_function=embeddings)

        if show_similarity:
            query_results = db.similarity_search_with_score(query=prompt, k=num_results)
            if not query_results:
                logging.info(f"No results found for query: {prompt}")
                return
            return format_results_with_score(query_results)
        else:
            query_results = db.similarity_search(query=prompt, k=num_results)
            if not query_results:
                logging.info(f"No results found for query: {prompt}")
                return
            return format_results_without_score(query_results)
    except Exception as e:
        logging.error(f"Error during similarity search: {str(e)}")
        return
