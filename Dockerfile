FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY agent.py .
COPY webhook.py .
COPY .claude/ .claude/

# Expose webhook port
EXPOSE 8000

# Run the webhook server
CMD ["uvicorn", "webhook:app", "--host", "0.0.0.0", "--port", "8000"]
