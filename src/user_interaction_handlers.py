"""
Handles for Query Writer GPT Web UI

This module provides a set of handler functions for
    managing user interactions in the Query Writer GPT Streamlit application.
It includes handlers for:
- Uploading and processing PDF files.
- Clearing the existing database.
- Performing similarity searches.
- User confirmation for various actions.

Dependencies:
- logging: For logging information and errors.
- streamlit: For creating the web UI and managing state.
- similarity_search: For similarity search functionalities.
- langchain.vectorstores: For vector storage utilities.
- langchain.document_loaders: For document loading utilities.
- langchain.embeddings: For text embeddings.

"""

import logging
import streamlit as st
import os

from similarity_search import similarity_search
from langchain.vectorstores import Chroma
from langchain.document_loaders import PyPDFLoader
from langchain.embeddings import HuggingFaceEmbeddings
from pathlib import Path

logging.basicConfig(level=logging.INFO)


def handle_pdf_upload(embeddings: HuggingFaceEmbeddings, text_splitter,
                      collection_name, persist_directory, uploaded_pdf):
    """
    Handle PDF upload, process the text, and add it to the Chroma database.

    Args:
        embeddings (HuggingFaceEmbeddings): The Hugging Face embeddings model to use for similarity computation.
        text_splitter: A text splitting utility.
        collection_name (str): The name of the Chroma database collection.
        persist_directory (str): The directory for database persistence.
        uploaded_pdf: The uploaded PDF file.

    Returns:
        None
    """

    directory_path = "./source_documents"
    file_path = Path(f"{directory_path}/{uploaded_pdf.name}")
    if os.path.exists(file_path):
        st.write(f"File {uploaded_pdf.name} already exists.")
        return
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    with open(file_path, "wb") as file:
        file.write(uploaded_pdf.read())
        file.close()

    loader = PyPDFLoader(str(file_path))
    docs = loader.load_and_split(text_splitter)
    Chroma.from_documents(documents=docs, embedding=embeddings,
                          collection_name=collection_name,
                          persist_directory=persist_directory)
    st.write(f"File {uploaded_pdf.name} processed and added to the database!")


def handle_similarity_search(embeddings: HuggingFaceEmbeddings, collection_name,
                             persist_directory, show_similarity, query, k):
    """
    Perform a similarity search on the Chroma database using the given query and parameters.

    Args:
        embeddings (HuggingFaceEmbeddings): The Hugging Face embeddings model to use for similarity computation.
        collection_name (str): The name of the Chroma database collection to search in.
        persist_directory (str): The directory where the database is persisted.
        show_similarity (bool): Whether to show similarity scores.
        query (str): The text query for the similarity search.
        k (int): The number of top results to retrieve.

    Returns:
        List[Tuple[str, float]]: A list of tuples containing the matched document IDs and their similarity scores.
    """

    # Call the similarity search function
    results = similarity_search(prompt=query,
                                show_similarity=show_similarity,
                                embeddings=embeddings,
                                collection_name=collection_name,
                                persist_directory=persist_directory,
                                num_results=k)

    # Display the results with improved readability
    st.markdown("### Similarity Search Results")
    for i, result in enumerate(results):
        st.markdown("---")
        formatted_result = result.replace('\n', '<br/>')
        st.markdown(f"<font size=4>{formatted_result}</font>", unsafe_allow_html=True)
    # Call the similarity search function
    results = similarity_search(prompt=query,
                                show_similarity=show_similarity,
                                embeddings=embeddings,
                                collection_name=collection_name,
                                persist_directory=persist_directory,
                                num_results=k)

    # Display the results with improved readability
    st.markdown("### Similarity Search Results")
    for i, result in enumerate(results):
        st.markdown("---")
        st.markdown(f"**Result {i + 1}**")
        formatted_result = result.replace('', '<br/>')
        st.markdown(f"<font size=4>{formatted_result}</font>", unsafe_allow_html=True)


def remove_directory_recursive(directory: Path):
    """
    Remove a directory and all its contents recursively.

    Args:
        directory (Path): The directory to remove.

    Returns:
        None
    """

    for child in directory.iterdir():
        if child.is_file():
            child.unlink()
        elif child.is_dir():
            remove_directory_recursive(child)
    directory.rmdir()


def clear_directory(directory_path: Path):
    """
    Clear the contents of a directory without deleting the directory itself.

    Args:
        directory_path (Path): The directory to clear.

    Returns:
        None
    """

    for item in directory_path.iterdir():
        if not item.name.startswith('.git'):
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                remove_directory_recursive(item)


def handle_clear_database():
    """
    Clear the database by deleting all the entries in the specified Chroma collection.

    Args:

    Returns:
        None
    """

    try:
        logging.info('User confirmed to clear the database.')
        clear_directory(Path('./src/source_documents'))
        clear_directory(Path('./src/db'))
        st.success('Database and source documents cleared.')
        logging.info('Successfully cleared the database and source documents.')

    except Exception as e:
        st.error(f'An error occurred: {e}')
        logging.error(f'An error occurred while clearing the database: {e}')


def handle_get_list_of_files():
    """
    Retrieve and display a list of all the files currently stored in the database.

    Args:

    Returns:
        List[str]: A list of file names.
    """

    directory_path = "./source_documents"

    # Check if the directory exists
    if not os.path.exists(directory_path):
        st.warning(f"The directory {directory_path} does not exist.")
        return

    # List all PDF files in the directory
    file_names = [f for f in os.listdir(directory_path)
                  if os.path.isfile(os.path.join(directory_path, f)) and f.lower().endswith('.pdf')]

    # Display the list to the user
    if len(file_names) == 0:
        st.info("No files found in the directory.")
    else:
        st.info("List of files in the directory:")
        for file_name in file_names:
            st.write(file_name)


# if __name__ == '__main__':
