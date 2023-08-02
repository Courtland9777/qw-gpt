# pdf_utils.py
import logging
from pathlib import Path


def has_pdf_files(directory_path: Path) -> bool:
    """Checks if the directory contains any PDF files."""
    logging.info("Checking for PDF files...")
    try:
        files = directory_path.glob('*.pdf')
        return any(files)
    except Exception as e:
        logging.error(f"An error occurred while checking for PDF files: {str(e)}")
        return False


def load_processed_files(file_path: Path) -> set:
    """Loads a list of processed files from a text file."""
    logging.info("Loading processed files...")
    try:
        if not file_path.exists():
            return set()
        with file_path.open('r') as file:
            return set(line.strip() for line in file)
    except Exception as e:
        logging.error(f"An error occurred while loading processed files: {str(e)}")
        return set()


def add_processed_file(file_path: Path, file_name: str):
    """Appends a processed file name to a text file."""
    try:
        with file_path.open('a') as file:
            file.write(file_name + '\n')
        logging.info(f"File {file_name} processed and added to the list.")
    except Exception as e:
        logging.error(f"An error occurred while adding a processed file: {str(e)}")
