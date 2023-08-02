import logging
import os
import sys

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)


def main(prompt: str) -> None:
    """
    Run a similarity search on the given query and print the results.

    Args:
        prompt (str): The query to search for.
    """
    try:
        model_name = os.getenv('MODEL_NAME', 'all-MiniLM-L6-v2')
        embeddings = HuggingFaceEmbeddings(model_name=model_name)
        collection_name = os.getenv('COLLECTION_NAME', 'index')
        persist_directory = os.getenv('PERSIST_DIRECTORY', './db')
        db = Chroma(collection_name=collection_name,
                    persist_directory=persist_directory,
                    embedding_function=embeddings)
    except Exception as e:
        logging.error(f"An error occurred during setup: {str(e)}")
        return

    try:
        query_results = db.similarity_search(prompt, k=int(os.getenv('K', '5')))
    except Exception as e:
        logging.error(f"An error occurred during search: {str(e)}")
        return

    if not query_results:
        logging.info(f"No results found for query: {prompt}")
        return

    logging.info(f"\nSearch results for query: '{prompt}'\n")
    for i, doc in enumerate(query_results, 1):
        logging.info(f"Result {i}")
        logging.info(f"Source: {doc.metadata['source']}")
        logging.info(f"Page: {doc.metadata['page']}")
        logging.info(f"Content:\n{doc.page_content}\n")
        logging.info('-' * 80)  # print a line to separate results


if __name__ == "__main__":
    # Check that a query was passed in
    if len(sys.argv) < 2:
        logging.error(
            "You must supply a query string. Usage: python script.py \"<query>\"")
        exit(1)
    query = sys.argv[1]
    main(query)
