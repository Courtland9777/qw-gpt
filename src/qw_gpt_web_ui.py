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
from chromadb.api.models import Collection

from user_interaction_handlers import (
    handle_pdf_upload,
    handle_clear_database,
    handle_similarity_search,
    handle_get_list_of_files,
    remove_file_from_db)
from pathlib import Path
from loaders import load_chroma_client, load_huggingface_model, get_or_create_index_collection


st.title("Query Writer GPT")


def configure_sidebar(option: str):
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

    # Button to clear database and its handler
    if st.sidebar.button("Clear Database"):
        clear_db_response = handle_clear_database()
        st.write(clear_db_response)

    return chunk_size_slider, chunk_overlap_slider, show_similarity_slider


def file_names():
    return handle_get_list_of_files()


def main():
    """
    Main function to handle the Streamlit UI logic.
    """
    if "select_box" not in st.session_state:
        st.session_state.options = file_names()

    option = ""
    # Sidebar Configuration
    chunk_size, chunk_overlap, show_similarity = configure_sidebar(option)

    if not file_names:
        st.info("No files found in the database.")
    else:
        option = st.selectbox(label="Files in Database", key="select_box", index=0, options=st.session_state.options,
                              placeholder="Select...")
        # for file_name in file_names:
        #    st.write(file_name)

    if st.button("Remove Selected File from Database"):
        if not option == "":
            result = remove_file_from_db(option)
            st.session_state.options = file_names()
            st.write(result)

    # File Upload Section
    st.header("Add PDF to Database")
    uploaded_pdf = st.file_uploader("Add file to source documents", type=["pdf"], key="unique_key")

    # Initialize the session state for uploaded file if it doesn't exist
    if 'uploaded_file' not in st.session_state:
        st.session_state.uploaded_file = None

    # If there's a new uploaded file, update the session state and process it
    if uploaded_pdf is not None and st.session_state.uploaded_file != uploaded_pdf:
        st.session_state.uploaded_file = uploaded_pdf
        # Handle PDF upload and ingestion
        upload_response = handle_pdf_upload(chunk_size, chunk_overlap,
                                            uploaded_pdf=uploaded_pdf)
        st.session_state.options = file_names()
        st.write(upload_response)

    # Similarity Search Section
    st.header("Similarity Search")
    with st.form(key='similarity_search_form'):
        query = st.text_input("Enter your query:")
        k = st.slider("Number of results:", min_value=1, max_value=20, value=5)
        submit_button = st.form_submit_button("Search")

        if submit_button:
            # Handle similarity search and display
            results = handle_similarity_search(show_similarity=show_similarity,
                                               query=query,
                                               k=k)
            if results is not None:
                st.markdown("### Similarity Search Results")
                for i, result in enumerate(results):
                    st.markdown("---")
                    formatted_result = result.replace('\n', '<br/>')
                    st.markdown(f"<font size=4>{formatted_result}</font>", unsafe_allow_html=True)


if __name__ == '__main__':
    embeddings = load_huggingface_model()
    chroma_collection: Collection = get_or_create_index_collection()
    main()
