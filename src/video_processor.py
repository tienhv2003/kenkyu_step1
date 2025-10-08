"""
Video Processing Module
"""

import cv2
import os
import numpy as np
from typing import Optional, Tuple
from .model_inference import LicensePlateDetector
from .roi_manager import ROIManager
from .utils import ensure_directory_exists


class VideoProcessor:
    """
    Main video processing class
    """
    
    def __init__(self, config: dict):
        """
        Initialize video processor with configuration
        
        Args:
            config (dict): Configuration dictionary
        """
        self.config = config
        self.detector = None
        self.roi_manager = None
        self.setup_components()
    
    def setup_components(self) -> None:
        """
        Setup detector and ROI manager
        """
        # Initialize detector
        model_config = self.config['model']
        self.detector = LicensePlateDetector(
            model_path=model_config['path'],
            confidence_threshold=model_config['confidence_threshold'],
            iou_threshold=model_config['iou_threshold']
        )
        
        # Initialize ROI manager
        roi_config = self.config['roi']
        if roi_config['enabled']:
            # Kiểm tra xem có sử dụng interactive selection không
            if roi_config.get('interactive_selection', False):
                self.roi_manager = ROIManager()  # Khởi tạo không có coordinates
            else:
                self.roi_manager = ROIManager(
                    x1=roi_config['x1'],
                    y1=roi_config['y1'],
                    x2=roi_config['x2'],
                    y2=roi_config['y2']
                )
        
        # Ensure output directories exist
        ensure_directory_exists(self.config['output']['cropped_plates_dir'])
    
    def setup_roi_interactive(self, video_path: str, frame_number: int = 0) -> bool:
        """
        Setup ROI bằng cách chọn interactive từ video
        
        Args:
            video_path (str): Đường dẫn đến video
            frame_number (int): Số frame để hiển thị
            
        Returns:
            bool: True nếu ROI được setup thành công
        """
        if self.roi_manager is None:
            print("Error: ROI manager chưa được khởi tạo")
            return False
        
        print(f"\n=== Interactive ROI Selection ===")
        print(f"Video: {video_path}")
        print(f"Frame: {frame_number}")
        
        success = self.roi_manager.set_roi_from_video(video_path, frame_number)
        
        if success:
            print(f"ROI đã được set: ({self.roi_manager.x1}, {self.roi_manager.y1}, {self.roi_manager.x2}, {self.roi_manager.y2})")
        else:
            print("Không thể setup ROI interactive")
        
        return success
    
    def process_video(self, input_video_path: str) -> None:
        """
        Process video file and extract license plates
        
        Args:
            input_video_path (str): Path to input video file
        """
        if not os.path.exists(input_video_path):
            raise FileNotFoundError(f"Input video not found: {input_video_path}")
        
        # Open video capture
        cap = cv2.VideoCapture(input_video_path)
        if not cap.isOpened():
            raise RuntimeError(f"Could not open video file: {input_video_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video properties: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Setup video writer for annotated output
        output_config = self.config['output']
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(
            output_config['annotated_video_path'],
            fourcc,
            self.config['video']['output_fps'],
            (width, height)
        )
        
        # Check if video writer is initialized properly
        if not out.isOpened():
            print(f"Warning: Could not initialize video writer for {output_config['annotated_video_path']}")
            print("Video output will not be saved")
            out = None
        else:
            print(f"Video writer initialized successfully: {output_config['annotated_video_path']}")
        
        # Processing parameters
        skip_frames = self.config['frame_sampling']['skip_frames']
        plate_counter = self.config['output']['plate_filename_counter_start']
        frame_count = 0
        processed_frames = 0
        
        print(f"Starting video processing with frame skip = {skip_frames}")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Skip frames based on configuration
                if frame_count % skip_frames != 0:
                    # Still write the frame to output video (without processing)
                    if out is not None:
                        if self.roi_manager:
                            frame_with_roi = self.roi_manager.draw_roi_overlay(frame)
                            out.write(frame_with_roi)
                        else:
                            out.write(frame)
                    continue
                
                processed_frames += 1
                print(f"Processing frame {frame_count}/{total_frames} (processed: {processed_frames})")
                
                # Process frame
                processed_frame = self.process_frame(frame, plate_counter)
                
                # Write processed frame to output video
                if out is not None:
                    out.write(processed_frame)
                
                # Update plate counter
                plate_counter += 1
        
        except KeyboardInterrupt:
            print("Processing interrupted by user")
        
        finally:
            # Cleanup
            cap.release()
            if out is not None:
                out.release()
            cv2.destroyAllWindows()
            
            print(f"Processing completed!")
            print(f"Total frames processed: {processed_frames}")
            print(f"License plates saved: {plate_counter - self.config['output']['plate_filename_counter_start']}")
            print(f"Annotated video saved to: {output_config['annotated_video_path']}")
    
    def process_frame(self, frame: np.ndarray, plate_counter: int) -> np.ndarray:
        """
        Process a single frame
        
        Args:
            frame (np.ndarray): Input frame
            plate_counter (int): Current plate counter for naming
            
        Returns:
            np.ndarray: Processed frame with annotations
        """
        # Extract ROI if enabled
        if self.roi_manager:
            roi_frame = self.roi_manager.extract_roi(frame)
        else:
            roi_frame = frame
        
        # Detect license plates in ROI
        detections = self.detector.detect_license_plates(roi_frame)
        
        # Adjust detection coordinates if ROI is used
        if self.roi_manager:
            detections = self.roi_manager.adjust_detection_coordinates(detections)
        
        # Save cropped license plates
        for detection in detections:
            cropped_plate = self.detector.crop_license_plate(frame, detection)
            if cropped_plate is not None:
                self.save_cropped_plate(cropped_plate, plate_counter)
                plate_counter += 1
        
        # Draw detections on frame
        annotated_frame = self.detector.draw_detections(frame, detections)
        
        # Draw ROI overlay if enabled
        if self.roi_manager:
            annotated_frame = self.roi_manager.draw_roi_overlay(annotated_frame)
        
        return annotated_frame
    
    def save_cropped_plate(self, cropped_plate: np.ndarray, plate_counter: int) -> None:
        """
        Save cropped license plate image
        
        Args:
            cropped_plate (np.ndarray): Cropped license plate image
            plate_counter (int): Plate counter for filename
        """
        output_dir = self.config['output']['cropped_plates_dir']
        prefix = self.config['output']['plate_filename_prefix']
        filename = f"{prefix}{plate_counter:03d}.jpg"
        filepath = os.path.join(output_dir, filename)
        
        try:
            cv2.imwrite(filepath, cropped_plate)
            print(f"Saved license plate: {filename}")
        except Exception as e:
            print(f"Error saving license plate {filename}: {e}")
