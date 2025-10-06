"""Health service for server health checks."""

import logging
from typing import Dict, Any


class HealthService:
    """Service for health check operations."""
    
    def __init__(self, logger: logging.Logger, version: str = "1.0.0"):
        """
        Initialize health service.
        
        Args:
            logger: Logger instance for logging operations
            version: API version string
        """
        self.logger = logger
        self.version = version
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get current health status of the server.
        
        Returns:
            Dictionary containing health status information
        """
        self.logger.debug("Health check requested")
        
        return {
            "status": "healthy",
            "version": self.version,
            "message": "Server is running"
        }
