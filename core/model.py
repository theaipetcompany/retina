"""
YOLO model handling module.
"""

from ultralytics import YOLO # pylint: disable=import-error


class YOLODetector:
    """Class for handling YOLO object detection."""
    
    def __init__(self, model_path):
        """
        Initialize the YOLO detector.
        
        Args:
            model_path: Path to the YOLO model file
        """
        self.model = YOLO(model_path, task='detect')
        self.labels = self.model.names
    
    def detect(self, frame, conf_threshold=0.5, verbose=False):
        """
        Run object detection on a frame.
        
        Args:
            frame: Input image frame
            conf_threshold: Confidence threshold for detections
            verbose: Whether to print verbose output
            
        Returns:
            detections: List of detection results
            object_count: Number of detected objects
        """
        # Run inference on frame
        results = self.model(frame, verbose=verbose)
        
        # Extract results
        detections = results[0].boxes
        
        # Process detections
        processed_detections = []
        object_count = 0
        
        for i in range(len(detections)):
            # Get bounding box coordinates
            xyxy_tensor = detections[i].xyxy.cpu()
            xyxy = xyxy_tensor.numpy().squeeze()
            xmin, ymin, xmax, ymax = xyxy.astype(int)
            
            # Get bounding box class ID and name
            class_idx = int(detections[i].cls.item())
            class_name = self.labels[class_idx]
            
            # Get bounding box confidence
            conf = detections[i].conf.item()
            
            # Only include detections above threshold
            if conf > conf_threshold:
                detection_info = {
                    'bbox': (xmin, ymin, xmax, ymax),
                    'class_idx': class_idx,
                    'class_name': class_name,
                    'confidence': conf
                }
                processed_detections.append(detection_info)
                object_count += 1
        
        return processed_detections, object_count
