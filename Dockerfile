# Use a lightweight Python 3.13 base image.
FROM python:3.13-slim

# Prevent Python from creating unnecessary cache files.
ENV PYTHONDONTWRITEBYTECODE=1

# Send Python logs directly to the container output.
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container.
WORKDIR /app

# Copy Python dependencies first.
# This helps Docker reuse the dependency layer when application code changes.
COPY requirements.txt .

# Install application dependencies without retaining pip cache.
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* && pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir --upgrade "msgpack>=1.2.3" "setuptools>=78.1.1" "urllib3>=2.8.0"

# Copy the Flask application into the container.
COPY app/ ./app/

# Create a non-root user for improved container security.
RUN addgroup --system app && adduser --system --ingroup app app

# Run the application as the non-root user.
USER app

# Document the port used by the Flask application.
EXPOSE 5000

# Start the Flask application.
CMD ["python", "-m", "app.main"]
