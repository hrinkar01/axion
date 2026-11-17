FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose HTTP port
EXPOSE 8000

# Run AXION standalone deception node
CMD ["uvicorn", "gateway:app", "--host", "0.0.0.0", "--port", "8000"]
