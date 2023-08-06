import os
# pdf_utils.py
import logging
from pathlib import Path


def has_pdf_file_objs(directory_path: Path) -> bool:
    """Checks if the directory contains any PDF files."""
    try:
        logging.info("Checking for PDF files...")
        files = directory_path.glob('*.pdf')
        return any(files)
    except Exception as e:
        logging.error(f"An error occurred while checking for PDF files: {str(e)}")
        return False


def load_processed_file_objs(file_path: Path) -> set:
    """Loads a list of processed files from a text file."""
    logging.info("Loading processed files...")
    try:
        if not file_path.is_file():
            raise FileNotFoundError(f"{file_path} is not a valid file path.")
        with file_path.open('r') as file:
            return set(line.strip() for line in file)
    except Exception as e:
        logging.exception("An error occurred while loading processed files:")
        raise


def add_processed_file_obj(file_path: Path, file_name: str):
    """Appends a processed file name to a text file."""
    if file_path.exists() and file_path.is_file() and file_name:
        try:
            with open(os.path.join(file_path, file_name), 'a') as file:
                file.write(file_name + '\n')
            logging.info(f"File {file_name} processed and added to the list.")
        except Exception as e:
            logging.error(f"An error occurred while adding a processed file: {str(e)}")
    else:
        logging.error(f"Invalid file_path or file_name provided.")
