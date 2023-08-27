# Query Writer GPT Web UI

## Description

This repository contains the source code for the Query Writer GPT Web UI, an application designed for document management and text similarity search. The application is built using Streamlit and offers features like PDF uploading, similarity search, and database management.

## Table of Contents

1. [Features](#features)
2. [Installation](#installation)
3. [Usage](#usage)
4. [Dependencies](#dependencies)
5. [Contributing](#contributing)
6. [License](#license)

## Features

- **PDF Upload**: Users can upload PDF documents for processing.
- **Similarity Search**: Perform text similarity searches on the uploaded documents.
- **Database Management**: Clear the existing database and manage uploaded files.

### Modules

1. **qw_gpt_web_ui.py**: Main web UI built using Streamlit.
2. **similarity_search.py**: Utilities for setting up and performing similarity searches.
3. **user_interaction_handlers.py**: Handler functions for managing user interactions.

## Installation

Clone this repository and navigate to the project directory. Then, install the required packages:

```
git clone https://github.com/yourusername/QueryWriterGPTWebUI.git
cd QueryWriterGPTWebUI
pip install -r requirements.txt
```

## Usage

To run the application, use the following command:

```
streamlit run qw_gpt_web_ui.py
```

## Dependencies

- Streamlit
- langchain.text_splitter
- langchain.embeddings
- langchain.vectorstores
- Other dependencies can be found in `requirements.txt`.

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## License

All rights reserved
