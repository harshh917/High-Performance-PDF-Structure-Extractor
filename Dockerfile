# Use a slim, official Python image for a smaller footprint
FROM --platform=linux/amd64 python:3.10-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file first to leverage Docker's layer caching
# (We will create this file in the next step)
COPY requirements.txt .

# Install dependencies using the requirements file
# --no-cache-dir keeps the image size smaller
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project code
COPY process_pdfs.py .

# Define the command to run when the container starts
CMD ["python", "process_pdfs.py"]
