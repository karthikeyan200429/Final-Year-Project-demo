# Use Ubuntu as it has very reliable mirrors on Render
FROM ubuntu:22.04

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive

# Install Python and Tesseract core
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    tesseract-ocr \
    libgl1-mesa-glx \
    libglib2.0-0 \
    wget \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Set python3.11 as default python
RUN ln -s /usr/bin/python3.11 /usr/bin/python

# Download only the necessary Indian language files directly from GitHub
# This is much faster and bypasses the apt mirror issues (Exit code 100)
WORKDIR /usr/share/tesseract-ocr/4.00/tessdata/
RUN wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/hin.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/tam.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/tel.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/kan.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/mal.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/ben.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/mar.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/guj.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/pan.traineddata && \
    wget -q https://github.com/tesseract-ocr/tessdata_best/raw/main/urd.traineddata

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Expose port and start gunicorn
EXPOSE 10000
CMD gunicorn --bind 0.0.0.0:10000 app:app
