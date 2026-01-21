FROM python:3.12-slim

WORKDIR /app

# Install curl for healthchecks
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt \
 && pip install -U ddgs

# Copy application code
COPY . .

# Environment variables (better to pass via docker-compose)
ENV PYTHONUNBUFFERED=1

# Expose Gradio port
EXPOSE 7860

# Run the Gradio app
CMD ["python", "-u", "app_gradio.py"]
