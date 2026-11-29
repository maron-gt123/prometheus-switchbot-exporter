
# Python runtime
FROM python:3.13-slim

# Container working directory
WORKDIR /app

# Create non-root user
RUN useradd --system --uid 10001 --create-home app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY src/ ./src/

# Prepare external configuration mount point
RUN mkdir -p /app/config \
    && chown app:app /app/config

# Runtime configuration
ENV CONFIG_FILE=/app/config/config.yml

# Run as non-root
USER app

# Start exporter
CMD ["python", "-u", "src/sw-thermometer-exporter.py"]
