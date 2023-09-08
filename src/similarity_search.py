import logging
from typing import Optional, List
from chromadb.api.models.Collection import Collection
from chromadb.api.types import QueryResult
logging.basicConfig(level=logging.INFO)


def format_results(query_results: QueryResult, show_similarity: bool) -> List[str]:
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


def similarity_search(prompt: str, show_similarity: bool, num_results: int, chroma_collection: Collection) \
        -> Optional[List[str]]:
    """
    Run a similarity search on the given query and print the results.
    Args:
        prompt (str): The query string for the similarity search.
        show_similarity (bool): Flag to determine if similarity scores should be displayed in the results.
        num_results (int): Number of top similarity results to fetch.
        chroma_collection (Collection): The Chroma database collection.
    """

    try:
        query_results: QueryResult = chroma_collection.query(query_texts=prompt, n_results=num_results)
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
