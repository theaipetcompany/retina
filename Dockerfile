# =============================================================================
# Retina Computer Vision API - Dockerfile
# Simplified containerization for development and production
# Supports both x86_64 and ARM64 architectures
# =============================================================================

FROM python:3.11-slim

# Build arguments for architecture-specific optimizations
ARG TARGETPLATFORM
ARG BUILDPLATFORM

# Metadata labels for better container management
LABEL maintainer="Retina Computer Vision Team" \
      description="Container for Retina Computer Vision API" \
      version="1.0.0" \
      org.opencontainers.image.title="Retina Computer Vision API" \
      org.opencontainers.image.description="Computer vision API with YOLO object detection and emotion analysis" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.vendor="The AI Pet Company"

# Install system dependencies
# Architecture-specific dependencies
RUN apt-get update && apt-get install -y \
    # OpenCV dependencies (headless)
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgthread-2.0-0 \
    libgl1 \
    libgtk-3-0 \
    libgdk-pixbuf-xlib-2.0-0 \
    # Camera support (optional)
    libv4l-0 \
    # General utilities
    curl \
    && if [ "$TARGETPLATFORM" = "linux/arm64" ]; then \
        # ARM64 specific runtime dependencies for OpenCV and ML
        apt-get install -y \
            libatlas-base-dev \
            libhdf5-dev \
            libhdf5-serial-dev \
            libatlas3-base \
            libgfortran5 \
            libjpeg-dev \
            libpng-dev \
            libtiff-dev \
            libavcodec-dev \
            libavformat-dev \
            libswscale-dev \
            libv4l-dev \
            libxvidcore-dev \
            libx264-dev \
            libgtk-3-dev \
            libcanberra-gtk* \
            libatk-adaptor \
            libgail-common \
            libatk-bridge2.0-dev \
            libatspi2.0-dev; \
    fi \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create non-root user for security
RUN groupadd -r retina && useradd -r -g retina retina

# Set working directory
WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY --chown=retina:retina . .

# Create necessary directories with proper permissions
RUN mkdir -p /app/models /app/logs /app/data && \
    chown -R retina:retina /app

# Switch to non-root user for security
USER retina

# Environment variables for configuration
ENV PYTHONPATH=/app:/home/retina/.local/lib/python3.11/site-packages \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=6000 \
    HOST=0.0.0.0 \
    MODEL_PATH=yolo11n.pt \
    CONFIDENCE_THRESHOLD=0.5 \
    INITIAL_MODE=FOCUS \
    LOG_LEVEL=INFO \
    # OpenCV headless configuration
    OPENCV_HEADLESS=1 \
    QT_QPA_PLATFORM=offscreen

# Raspberry Pi specific optimizations
ARG TARGETPLATFORM
ENV TARGETPLATFORM=${TARGETPLATFORM}
RUN if [ "$TARGETPLATFORM" = "linux/arm64" ]; then \
    echo "Configuring for Raspberry Pi ARM64..." && \
    # Reduce model size for ARM64 if needed
    export MODEL_SIZE="nano" && \
    # Set threading optimizations for ARM64
    export OMP_NUM_THREADS=4 && \
    export MKL_NUM_THREADS=4 && \
    # Set memory limits appropriate for Raspberry Pi
    export MALLOC_TRIM_THRESHOLD_=0 && \
    export MALLOC_MMAP_THRESHOLD_=0; \
    fi

# Expose port
EXPOSE ${PORT}

# Health check for container orchestration
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# Create volume mount points for persistent data
VOLUME ["/app/models", "/app/logs", "/app/data"]

# Default command with proper signal handling
CMD ["python", "run_server.py"]
