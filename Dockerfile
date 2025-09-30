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
LABEL maintainer="The AI Pet Company" \
      description="Container for Retina Computer Vision API" \
      version="1.0.0" \
      org.opencontainers.image.title="Retina Computer Vision API" \
      org.opencontainers.image.description="Computer vision API with YOLO object detection and emotion analysis" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.vendor="The AI Pet Company"

# Install essential system dependencies
# Minimal set for OpenCV, PyTorch, and basic functionality
RUN set -eux; \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        # Essential libraries for OpenCV
        libglib2.0-0 \
        libsm6 \
        libxext6 \
        libxrender1 \
        libgomp1 \
        libgtk-3-0 \
        libgdk-pixbuf-xlib-2.0-0 \
        # Camera support
        libv4l-0 \
        # Basic utilities
        curl \
        ca-certificates \
        # Required for numpy and scientific computing
        libatlas3-base \
        # OpenGL libraries for headless OpenCV
        libgl1-mesa-glx \
        libgl1 \
        libglu1-mesa \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean \
    && apt-get autoremove -y

# Create non-root user for security
RUN groupadd -r retina && useradd -r -g retina retina

# Set working directory
WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .

# Install Python dependencies
RUN set -eux; \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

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

# Set basic threading optimizations for resource-constrained environments
ENV OMP_NUM_THREADS=2 \
    MKL_NUM_THREADS=2 \
    MALLOC_TRIM_THRESHOLD_=0 \
    MALLOC_MMAP_THRESHOLD_=0

# Expose port
EXPOSE ${PORT}

# Health check for container orchestration
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# Create volume mount points for persistent data
VOLUME ["/app/models", "/app/logs", "/app/data"]

# Default command with proper signal handling
CMD ["python", "run_server.py"]
