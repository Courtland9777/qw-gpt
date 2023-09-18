import logging
from typing import Optional, List

from chromadb import QueryResult, Documents
from chromadb.api import API
from chromadb.api.models.Collection import Collection

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from langchain.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)


def format_results(query_results: list[Document], show_similarity: bool) -> List[str]:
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
        query_results: list[Document] = db.similarity_search(query=prompt, k=num_results)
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
