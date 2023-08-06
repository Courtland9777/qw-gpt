import argparse
import logging
import os

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma

logging.basicConfig(level=logging.INFO)

SEPARATOR_LINE = '-' * 80


def main(prompt: str, show_similarity: bool) -> None:
    """
    Run a similarity search on the given query and print the results.

    Args:
        prompt (str): The query to search for.
        show_similarity (bool): Whether to show similarity measures.
    """
    try:
        model_name = os.getenv('MODEL_NAME', 'all-MiniLM-L6-v2')
        embeddings = HuggingFaceEmbeddings(model_name=model_name)
        collection_name = os.getenv('COLLECTION_NAME', 'index')
        persist_directory = os.getenv('PERSIST_DIRECTORY', './chroma_db')
        chroma_db = Chroma(collection_name=collection_name,
                           persist_directory=persist_directory,
                           embedding_function=embeddings)
    except Exception as e:
        logging.error(f"An error occurred during setup: {str(e)}")
        return

    try:
        query_results = chroma_db.similarity_search(prompt, k=int(os.getenv('K', '5')))
    except Exception as e:
        logging.error(f"An error occurred during search: {str(e)}")
        return

    if not query_results:
        logging.info(f"No results found for query: {prompt}")
        return

    results = [
        f"Result {i}\nSource: {doc.metadata['source']}\nPage: {doc.metadata['page']}\nContent:\n{doc.page_content}\nSimilarity: {doc.similarity if show_similarity else ''}\n{SEPARATOR_LINE}"
        for i, doc in enumerate(query_results, 1)]
    logging.info(f"\nSearch results for query: '{prompt}'\n")
    logging.info('\n'.join(results))


if __name__ == "__main__":
    # Create the parser
    parser = argparse.ArgumentParser(description='Process some inputs.')

    # Add the arguments
    parser.add_argument('--prompt', type=str, help='The prompt to use for the AI model')
    parser.add_argument('--show_similarity', action='store_true',
                        help='If set, the AI will show similarity measures in the response')

    # Parse the arguments
    args = parser.parse_args()

    # If no prompt is provided, ask the user to enter one
    if args.prompt is None:
        args.prompt = input("Please enter a prompt: ")

    main(args.prompt, args.show_similarity)
