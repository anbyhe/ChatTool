FROM python:3.12-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    libpq-dev \
    python3-dev \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install uv for faster package management
RUN pip install uv

# Copy requirements file
COPY pyproject.toml .

# Install dependencies using uv
RUN uv venv
#RUN uv pip install -r requirements.txt

# Copy application code
# COPY server.py .
# COPY client-sse.py .
COPY . .

# Expose the port the server runs on
EXPOSE 5000

# Command to run the server
CMD ["uv", "run", "uvicorn", "apps.main:app", "--host", "0.0.0.0", "--port", "5000", "--loop", "asyncio"]