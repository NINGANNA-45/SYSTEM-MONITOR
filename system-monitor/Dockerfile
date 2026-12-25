# Use an official lightweight Python base image
FROM python:3.11-slim

# Prevent Python from buffering stdout/stderr or writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

# Install Python dependencies first for better Docker layer caching
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend and frontend source code
COPY backend/ ./backend/
COPY frontend/ ./frontend/

# Expose Flask's default port
EXPOSE 5000

# Start the Flask monitoring application
CMD ["python", "backend/app.py"]
