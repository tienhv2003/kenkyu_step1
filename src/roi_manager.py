"""
Region of Interest (ROI) Manager for video processing
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from .roi_selector import select_roi_interactive, select_roi_from_frame


class ROIManager:
    """
    Manages Region of Interest operations for video frames
    """
    
    def __init__(self, x1: int = None, y1: int = None, x2: int = None, y2: int = None):
        """
        Initialize ROI manager with coordinates
        
        Args:
            x1, y1, x2, y2 (int): ROI coordinates (top-left and bottom-right)
                                 If None, ROI will be set interactively
        """
        if all(coord is not None for coord in [x1, y1, x2, y2]):
            self.x1 = min(x1, x2)
            self.y1 = min(y1, y2)
            self.x2 = max(x1, x2)
            self.y2 = max(y1, y2)
        else:
            # ROI sẽ được set bằng interactive selection
            self.x1 = self.y1 = self.x2 = self.y2 = None
    
    def set_roi_coordinates(self, x1: int, y1: int, x2: int, y2: int) -> None:
        """
        Set ROI coordinates manually
        
        Args:
            x1, y1, x2, y2 (int): ROI coordinates
        """
        self.x1 = min(x1, x2)
        self.y1 = min(y1, y2)
        self.x2 = max(x1, x2)
        self.y2 = max(y1, y2)
    
    def set_roi_from_video(self, video_path: str, frame_number: int = 0) -> bool:
        """
        Set ROI bằng cách chọn interactive từ video
        
        Args:
            video_path (str): Đường dẫn đến video
            frame_number (int): Số frame để hiển thị
            
        Returns:
            bool: True nếu ROI được chọn thành công
        """
        try:
            roi_coords = select_roi_interactive(video_path, frame_number)
            if roi_coords:
                x1, y1, x2, y2 = roi_coords
                self.set_roi_coordinates(x1, y1, x2, y2)
                return True
            return False
        except Exception as e:
            print(f"Lỗi khi chọn ROI interactive: {e}")
            return False
    
    def set_roi_from_frame(self, frame: np.ndarray) -> bool:
        """
        Set ROI bằng cách chọn interactive từ frame
        
        Args:
            frame (np.ndarray): Frame để chọn ROI
            
        Returns:
            bool: True nếu ROI được chọn thành công
        """
        try:
            roi_coords = select_roi_from_frame(frame)
            if roi_coords:
                x1, y1, x2, y2 = roi_coords
                self.set_roi_coordinates(x1, y1, x2, y2)
                return True
            return False
        except Exception as e:
            print(f"Lỗi khi chọn ROI interactive: {e}")
            return False
    
    def is_roi_set(self) -> bool:
        """
        Kiểm tra xem ROI đã được set chưa
        
        Returns:
            bool: True nếu ROI đã được set
        """
        return all(coord is not None for coord in [self.x1, self.y1, self.x2, self.y2])
        
    def extract_roi(self, frame: np.ndarray) -> np.ndarray:
        """
        Extract ROI from frame
        
        Args:
            frame (np.ndarray): Input frame
            
        Returns:
            np.ndarray: ROI region (hoặc toàn bộ frame nếu ROI chưa được set)
        """
        if not self.is_roi_set():
            print("Warning: ROI chưa được set, sử dụng toàn bộ frame")
            return frame
        
        height, width = frame.shape[:2]
        
        # Ensure coordinates are within frame bounds
        x1 = max(0, min(self.x1, width))
        y1 = max(0, min(self.y1, height))
        x2 = max(x1, min(self.x2, width))
        y2 = max(y1, min(self.y2, height))
        
        return frame[y1:y2, x1:x2]
    
    def adjust_detection_coordinates(self, detections: list) -> list:
        """
        Adjust detection coordinates from ROI space to full frame space
        
        Args:
            detections (list): List of detections in ROI coordinates
            
        Returns:
            list: Adjusted detections in full frame coordinates
        """
        if not self.is_roi_set():
            # Nếu ROI chưa được set, coordinates đã ở trong frame space
            return detections
        
        adjusted_detections = []
        
        for detection in detections:
            # Unpack detection (x1, y1, x2, y2, confidence, class_id)
            x1, y1, x2, y2, conf, cls = detection
            
            # Adjust coordinates to full frame
            adj_x1 = x1 + self.x1
            adj_y1 = y1 + self.y1
            adj_x2 = x2 + self.x1
            adj_y2 = y2 + self.y1
            
            # Validate adjusted coordinates
            if adj_x1 < adj_x2 and adj_y1 < adj_y2:
                adjusted_detections.append((int(adj_x1), int(adj_y1), int(adj_x2), int(adj_y2), conf, cls))
            else:
                print(f"Warning: Invalid adjusted coordinates: ({adj_x1}, {adj_y1}, {adj_x2}, {adj_y2})")
        
        return adjusted_detections
    
    def draw_roi_overlay(self, frame: np.ndarray, alpha: float = 0.3) -> np.ndarray:
        """
        Draw ROI overlay on frame
        
        Args:
            frame (np.ndarray): Input frame
            alpha (float): Transparency of overlay
            
        Returns:
            np.ndarray: Frame with ROI overlay (hoặc frame gốc nếu ROI chưa được set)
        """
        if not self.is_roi_set():
            return frame
        
        overlay = frame.copy()
        
        # Draw semi-transparent rectangle
        cv2.rectangle(overlay, (self.x1, self.y1), (self.x2, self.y2), (0, 255, 0), 2)
        
        # Create mask for semi-transparent overlay
        mask = np.zeros_like(frame)
        cv2.rectangle(mask, (self.x1, self.y1), (self.x2, self.y2), (0, 255, 0), -1)
        
        # Apply overlay
        result = cv2.addWeighted(frame, 1 - alpha, overlay, alpha, 0)
        
        return result
    
    def is_point_in_roi(self, x: int, y: int) -> bool:
        """
        Check if a point is within ROI
        
        Args:
            x, y (int): Point coordinates
            
        Returns:
            bool: True if point is within ROI (hoặc True nếu ROI chưa được set)
        """
        if not self.is_roi_set():
            return True  # Nếu ROI chưa được set, coi như toàn bộ frame là ROI
        
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2
