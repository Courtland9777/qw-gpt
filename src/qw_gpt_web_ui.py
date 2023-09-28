"""
Query Writer GPT Web UI

This module provides a user interface for the Query Writer GPT application using Streamlit.
It offers the following features:
- Uploading PDF documents for processing.
- Clearing the existing database.
- Performing similarity searches on the uploaded documents.
- Displaying a list of uploaded files.

To run this UI, execute `streamlit run qw_gpt_web_ui.py`.

Dependencies:
- streamlit: For creating the web UI.
- langchain.text_splitter: For text splitting utilities.
- langchain.embeddings: For text embeddings.
- src.handles: For handling user interactions.

"""


import streamlit as st

from langchain.text_splitter import RecursiveCharacterTextSplitter
from user_interaction_handlers import (
    handle_pdf_upload,
    handle_clear_database,
    handle_similarity_search,
    handle_get_list_of_files)
from pathlib import Path
from loaders import load_chroma_client, load_huggingface_model, load_chroma_db

st.title("Query Writer GPT")


def configure_sidebar():
    """
    Configure the sidebar for user input and return the configurations.

    Returns:
        tuple: Contains chunk_size_slider, chunk_overlap_slider, show_similarity_slider
    """
    # Header for the sidebar
    st.sidebar.header("Configuration")

    # Slider for selecting the chunk size
    chunk_size_slider = st.sidebar.slider("Chunk Size:", min_value=300, max_value=2000, value=500)

    # Slider for selecting the chunk overlap
    chunk_overlap_slider = st.sidebar.slider("Chunk Overlap:", min_value=0, max_value=200, value=50)

    # Checkbox for showing similarity numbers
    show_similarity_slider = st.sidebar.checkbox("Show similarity numbers", value=False)

    # Button to list uploaded files and its handler
    if st.sidebar.button("List Uploaded Files"):
        file_names = handle_get_list_of_files(directory_path=directory_path, file_extension="pdf")

        if not file_names:
            st.info("No files found in the directory.")
        else:
            st.info("List of files in the directory:")
            for file_name in file_names:
                st.write(file_name.name)

    # Button to clear database and its handler
    if st.sidebar.button("Clear Database"):
        handle_clear_database(chroma_client)

    return chunk_size_slider, chunk_overlap_slider, show_similarity_slider


def main():
    """
    Main function to handle the Streamlit UI logic.
    """

    # Sidebar Configuration
    chunk_size, chunk_overlap, show_similarity = configure_sidebar()

    # Initialize the text splitter
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    # File Upload Section
    st.header("1. Upload and Ingest PDF")
    uploaded_pdf = st.file_uploader("Add file to source documents", type=["pdf"], key="uniquekey")

    # Initialize the session state for uploaded file if it doesn't exist
    if 'uploaded_file' not in st.session_state:
        st.session_state.uploaded_file = None

    # If there's a new uploaded file, update the session state and process it
    if uploaded_pdf is not None and st.session_state.uploaded_file != uploaded_pdf:
        st.session_state.uploaded_file = uploaded_pdf
        # Handle PDF upload and ingestion
        handle_pdf_upload(embeddings=embeddings, text_splitter=text_splitter,
                          uploaded_pdf=uploaded_pdf, collection_name="index",
                          chroma_client=chroma_client, directory_path=directory_path)

    # Similarity Search Section
    st.header("2. Similarity Search")
    with st.form(key='similarity_search_form'):
        query = st.text_input("Enter your query:")
        k = st.slider("Number of results:", min_value=1, max_value=20, value=5)
        submit_button = st.form_submit_button("Search")

        if submit_button:
            # Handle similarity search and display
            results = handle_similarity_search(show_similarity=show_similarity,
                                               query=query,
                                               k=k,
                                               chroma_db=chroma_db)
            st.markdown("### Similarity Search Results")
            for i, result in enumerate(results):
                st.markdown("---")
                formatted_result = result.replace('\n', '<br/>')
                st.markdown(f"<font size=4>{formatted_result}</font>", unsafe_allow_html=True)


if __name__ == '__main__':
    embeddings = load_huggingface_model()
    chroma_client = load_chroma_client()
    chroma_db = load_chroma_db(_chroma_client=chroma_client, collection_name="index", _embeddings=embeddings)
    directory_path: Path = Path("app/src/source_documents")
    # Create the directory if it doesn't exist
    directory_path.mkdir(parents=True, exist_ok=True)
    main()
