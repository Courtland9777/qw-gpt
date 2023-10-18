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
    handle_similarity_search,
    handle_get_list_of_files,
    remove_file_from_db)
from loaders import get_or_create_index_collection


st.title("Query Writer GPT")


def file_names():
    return handle_get_list_of_files()


def main():
    """
    Main function to handle the Streamlit UI logic.
    """
    if "select_box" not in st.session_state:
        st.session_state.options = file_names()

    option = ""

    if not file_names:
        st.info("No files found in the database.")
    else:
        option = st.selectbox(label="Files in Database", key="select_box", index=0, options=st.session_state.options,
                              placeholder="Select...")

    if st.button("Remove Selected File from Database"):
        if not option == "":
            result = remove_file_from_db(option)
            st.session_state.options = file_names()
            st.write(result)

    # File Upload Section
    st.header("Add PDF to Database")
    uploaded_pdf: list = st.file_uploader("Select one or more files to add to the database", type=["pdf"],
                                          accept_multiple_files=True,
                                          key="unique_key")

    # Get the filenames of the uploaded PDFs
    uploaded_filenames = [file.name for file in uploaded_pdf] if uploaded_pdf else []

    # Initialize the session state for uploaded filenames if it doesn't exist
    if 'uploaded_filenames' not in st.session_state:
        st.session_state.uploaded_filenames = []

    # If there's a new uploaded file, update the session state and process it
    if set(uploaded_filenames) != set(st.session_state.uploaded_filenames):
        st.session_state.uploaded_filenames = uploaded_filenames

        if uploaded_pdf:
            # Handle PDF upload and ingestion
            upload_response = handle_pdf_upload(uploaded_pdfs=uploaded_pdf)
            st.session_state.options = file_names()
            st.write(upload_response)

    # Similarity Search Section
    st.header("Similarity Search")
    with st.form(key='similarity_search_form'):
        query = st.text_input("Enter your query:")
        show_similarity = st.checkbox("Show similarity distance", value=False)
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
    chroma_collection: Collection = get_or_create_index_collection()
    main()
