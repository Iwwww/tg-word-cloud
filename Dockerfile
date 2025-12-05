FROM python:3.11-slim

# 1. Install system dependencies
# 'fonts-dejavu' is required for the wordcloud
# 'gcc' and 'build-essential' might be needed for compiling some python libs
RUN apt-get update && apt-get install -y \
    fonts-dejavu \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 2. Fix the font path to match your script's hardcoded path
# Your script looks for: /usr/share/fonts/TTF/DejaVuSans.ttf
# Debian installs to:    /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
RUN mkdir -p /usr/share/fonts/TTF && \
    ln -s /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf /usr/share/fonts/TTF/DejaVuSans.ttf

WORKDIR /app

# 3. Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy source code
COPY src/ ./src/

# Default command (can be overridden in compose)
CMD ["python", "src/get_messages.py"]

