FROM python:3.12-slim

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Python dependencies
COPY backend/requirements.txt ./requirements.txt
COPY backend/requirements.lock.txt ./requirements.lock.txt

RUN pip install --no-cache-dir \
    -r requirements.txt \
    -c requirements.lock.txt

# Copy application and data
COPY backend/ ./backend/
COPY data/ ./data/

# FastAPI port
EXPOSE 8000

# Start the application
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]