"""
Tests for Vision Stream Service

Following TDD approach - write tests first, then implement the service.
"""

import pytest
import numpy as np
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from server.services.vision_stream_service import VisionStreamService
from server.schemas.vision_stream import (
    VisionStreamFrame,
    VisionStreamConfig,
    DetectedObject,
    RecognizedFace,
)


@pytest.fixture
def mock_yolo_engine():
    """Mock YOLO engine for testing."""
    engine = Mock()
    engine.is_initialized.return_value = True
    engine.detect_objects.return_value = (
        [
            {
                'bbox': (100, 100, 200, 200),
                'class_idx': 0,
                'class_name': 'person',
                'confidence': 0.85
            },
            {
                'bbox': (300, 150, 400, 250),
                'class_idx': 16,
                'class_name': 'dog',
                'confidence': 0.92
            }
        ],
        2
    )
    return engine


@pytest.fixture
def mock_fr_engine():
    """Mock Facial Recognition engine for testing."""
    engine = Mock()
    engine.is_initialized.return_value = True
    engine.mode = Mock()
    engine.process_frame.return_value = (
        np.zeros((480, 640, 3), dtype=np.uint8),  # processed frame
        {
            'mode': 'RECOGNITION',
            'message': 'Recognition active',
            'data': {
                'recognized_faces': [
                    {
                        'name': 'Alice',
                        'person_id': 1,
                        'confidence': 75.5,
                        'bbox': [150, 120, 250, 220]
                    }
                ]
            }
        }
    )
    return engine


@pytest.fixture
def test_frame():
    """Create a test frame."""
    return np.zeros((480, 640, 3), dtype=np.uint8)


@pytest.fixture
def vision_stream_config():
    """Create test configuration (lite mode)."""
    return VisionStreamConfig(
        camera_id=0,
        resolution_width=640,
        resolution_height=480,
        detection_confidence=0.5,
        debug_mode=False,  # Lite mode by default
        include_frame=False,
        target_fps=15,
        enable_object_detection=True,
        enable_face_recognition=True
    )


@pytest.fixture
def vision_stream_config_debug():
    """Create test configuration (debug mode)."""
    return VisionStreamConfig(
        camera_id=0,
        resolution_width=640,
        resolution_height=480,
        detection_confidence=0.5,
        debug_mode=True,  # Debug mode enabled
        include_frame=False,
        target_fps=15,
        enable_object_detection=True,
        enable_face_recognition=True
    )


class TestVisionStreamService:
    """Test suite for Vision Stream Service."""
    
    def test_initialization(self, mock_yolo_engine, mock_fr_engine):
        """Test service initialization."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        assert service.yolo_engine == mock_yolo_engine
        assert service.fr_engine == mock_fr_engine
        assert service.frame_number == 0
        assert service.is_streaming is False
    
    def test_process_frame_with_detections(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test processing a frame with object detections."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process frame
        result = service.process_frame(
            frame=test_frame,
            config=vision_stream_config
        )
        
        # Verify result structure
        assert isinstance(result, VisionStreamFrame)
        assert result.frame_number == 1
        assert result.object_count == 2
        assert len(result.detected_objects) == 2
        assert result.detected_objects[0].class_name == 'person'
        assert result.detected_objects[1].class_name == 'dog'
        
        # In lite mode, these should be None
        assert result.fps is None
        assert result.frame_width is None
        assert result.frame_height is None
        assert result.metadata is None
        assert result.detected_objects[0].bbox is None
    
    def test_process_frame_with_face_recognition(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test processing a frame with face recognition."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process frame
        result = service.process_frame(
            frame=test_frame,
            config=vision_stream_config
        )
        
        # Verify face recognition results
        assert result.face_count == 1
        assert len(result.recognized_faces) == 1
        assert result.recognized_faces[0].name == 'Alice'
        assert result.recognized_faces[0].person_id == 1
        assert result.recognized_faces[0].confidence == 75.5
    
    def test_process_frame_without_object_detection(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test processing frame with object detection disabled."""
        vision_stream_config.enable_object_detection = False
        
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(
            frame=test_frame,
            config=vision_stream_config
        )
        
        # Should not call YOLO engine
        assert not mock_yolo_engine.detect_objects.called
        assert result.object_count == 0
        assert len(result.detected_objects) == 0
    
    def test_process_frame_without_face_recognition(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test processing frame with face recognition disabled."""
        vision_stream_config.enable_face_recognition = False
        
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(
            frame=test_frame,
            config=vision_stream_config
        )
        
        # Should not call FR engine
        assert not mock_fr_engine.process_frame.called
        assert result.face_count == 0
        assert len(result.recognized_faces) == 0
    
    def test_process_frame_with_base64_encoding(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config_debug
    ):
        """Test frame base64 encoding when requested (debug mode only)."""
        vision_stream_config_debug.include_frame = True
        
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(
            frame=test_frame,
            config=vision_stream_config_debug
        )
        
        # Should include base64 encoded frame in debug mode
        assert result.frame_base64 is not None
        assert isinstance(result.frame_base64, str)
        assert len(result.frame_base64) > 0
    
    def test_frame_number_increments(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test that frame number increments correctly."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process multiple frames
        result1 = service.process_frame(test_frame, vision_stream_config)
        result2 = service.process_frame(test_frame, vision_stream_config)
        result3 = service.process_frame(test_frame, vision_stream_config)
        
        assert result1.frame_number == 1
        assert result2.frame_number == 2
        assert result3.frame_number == 3
    
    def test_fps_calculation(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config_debug
    ):
        """Test FPS calculation in debug mode."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(test_frame, vision_stream_config_debug)
        
        # FPS should be calculated in debug mode
        assert result.fps is not None
        assert result.fps >= 0
        assert isinstance(result.fps, (int, float))
    
    def test_timestamp_format(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test timestamp is in ISO format."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(test_frame, vision_stream_config)
        
        # Should be able to parse as datetime
        timestamp = datetime.fromisoformat(result.timestamp)
        assert isinstance(timestamp, datetime)
    
    def test_metadata_inclusion(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config_debug
    ):
        """Test metadata is included in debug mode."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        result = service.process_frame(test_frame, vision_stream_config_debug)
        
        # Should include metadata in debug mode
        assert result.metadata is not None
        assert 'camera_id' in result.metadata
        assert result.metadata['camera_id'] == 0
    
    def test_error_handling_yolo_failure(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test error handling when YOLO engine fails."""
        # Make YOLO engine raise exception
        mock_yolo_engine.detect_objects.side_effect = Exception("YOLO error")
        
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Should handle error gracefully
        result = service.process_frame(test_frame, vision_stream_config)
        
        # Should return empty detections
        assert result.object_count == 0
        assert len(result.detected_objects) == 0
    
    def test_error_handling_fr_failure(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test error handling when FR engine fails."""
        # Make FR engine raise exception
        mock_fr_engine.process_frame.side_effect = Exception("FR error")
        
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Should handle error gracefully
        result = service.process_frame(test_frame, vision_stream_config)
        
        # Should return empty face results
        assert result.face_count == 0
        assert len(result.recognized_faces) == 0
    
    def test_reset_frame_number(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test resetting frame number."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process some frames
        service.process_frame(test_frame, vision_stream_config)
        service.process_frame(test_frame, vision_stream_config)
        
        # Reset
        service.reset()
        
        # Next frame should be 1
        result = service.process_frame(test_frame, vision_stream_config)
        assert result.frame_number == 1
    
    def test_lite_mode_excludes_debug_fields(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config
    ):
        """Test that lite mode excludes debug fields."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process frame in lite mode
        result = service.process_frame(test_frame, vision_stream_config)
        
        # Debug fields should be None in lite mode
        assert result.fps is None
        assert result.frame_width is None
        assert result.frame_height is None
        assert result.metadata is None
        assert result.detected_objects[0].bbox is None
        assert result.recognized_faces[0].bbox is None
    
    def test_debug_mode_includes_all_fields(
        self,
        mock_yolo_engine,
        mock_fr_engine,
        test_frame,
        vision_stream_config_debug
    ):
        """Test that debug mode includes all fields."""
        service = VisionStreamService(
            yolo_engine=mock_yolo_engine,
            fr_engine=mock_fr_engine
        )
        
        # Process frame in debug mode
        result = service.process_frame(test_frame, vision_stream_config_debug)
        
        # Debug fields should be present
        assert result.fps is not None
        assert result.frame_width == 640
        assert result.frame_height == 480
        assert result.metadata is not None
        assert result.metadata['camera_id'] == 0
        assert result.detected_objects[0].bbox is not None
        assert result.recognized_faces[0].bbox is not None