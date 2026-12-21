# One image for both the UI and the API, because they share the same code.
# docker-compose.yml chooses which one to start.
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first: Docker then reuses the installed packages
# when only our code changes, which makes rebuilds much faster.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501 8000

# Default: start the web UI. 0.0.0.0 makes it reachable from outside the container.
CMD ["streamlit", "run", "frontend/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
