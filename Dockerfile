# Use the official Python image from Docker Hub
FROM python:latest

# Set the working directory inside the container
WORKDIR /app

# Copy requirements.txt and install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project files into the container
COPY .. /app/

# Default command to run Streamlit app
CMD ["streamlit", "run", "src/qw_gpt_web_ui.py", "--server.port=8505"]
