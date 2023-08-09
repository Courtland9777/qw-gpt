import argparse
import logging
import os

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)

SEPARATOR_LINE = '-' * 80


def main(prompt: str, show_similarity: bool, model_name: str, collection_name: str, persist_directory: str, k: int) -> \
        None:
    """
    Run a similarity search on the given query and print the results.
    Args:
        prompt (str): The query string for the similarity search.
        show_similarity (bool): Flag to determine if similarity scores should be displayed in the results.
        model_name (str): Name of the HuggingFace model to use for embeddings.
        collection_name (str): Collection name for Chroma.
        persist_directory (str): Directory where Chroma collection is persisted.
        k (int): Number of top similarity results to fetch.
    """
    try:
        embeddings = HuggingFaceEmbeddings(model_name=model_name)
        db = Chroma(collection_name=collection_name,
                    persist_directory=persist_directory,
                    embedding_function=embeddings)
    except Exception as e:
        logging.error(f"An error occurred during setup: {str(e)}")
        return

    try:
        query_results = db.similarity_search(prompt, k=k)
    except Exception as e:
        logging.error(f"An error occurred during search: {str(e)}")
        return

    if not query_results:
        logging.info(f"No results found for query: {prompt}")
        return

    results = [
        (f"Result {i}\nSource: {doc.metadata['source']}\nPage: {doc.metadata['page']}\nContent:\n{doc.page_content}"
         f"\nSimilarity: {doc.similarity if show_similarity else ''}\n{SEPARATOR_LINE}")
        for i, doc in enumerate(query_results, 1)]
    logging.info(f"\nSearch results for query: '{prompt}'\n")
    logging.info('\n'.join(results))


if __name__ == "__main__":
    # Create the parser
    parser = argparse.ArgumentParser(description='Process some inputs.')

    # Add the arguments
    parser.add_argument('--prompt', type=str, help='The prompt to use for the AI model', required=True)
    parser.add_argument('--show_similarity', action='store_true', help='Show similarity measures')
    parser.add_argument('--model_name', type=str, default=os.getenv('MODEL_NAME', 'all-MiniLM-L6-v2'),
                        help='Model name for embeddings')
    parser.add_argument('--collection_name', type=str, default=os.getenv('COLLECTION_NAME', 'index'),
                        help='Collection name for Chroma')
    parser.add_argument('--persist_directory', type=str, default=os.getenv('PERSIST_DIRECTORY', './db'),
                        help='Directory to persist Chroma collection')
    parser.add_argument('--k', type=int, default=int(os.getenv('K', '5')),
                        help='Number of results for similarity search')

    args = parser.parse_args()
    main(args.prompt, args.show_similarity, args.model_name, args.collection_name, args.persist_directory, args.k)
