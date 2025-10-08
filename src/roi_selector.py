"""
Interactive ROI Selector Module
Cho phép người dùng chọn ROI bằng cách click và drag chuột trên video
"""

import cv2
import numpy as np
from typing import Tuple, Optional, Callable


class ROISelector:
    """
    Interactive ROI selector sử dụng mouse callback
    """
    
    def __init__(self, window_name: str = "Select ROI"):
        """
        Initialize ROI selector
        
        Args:
            window_name (str): Tên cửa sổ hiển thị
        """
        self.window_name = window_name
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.current_frame = None
        self.roi_coordinates = None
        self.scale_factor = 1.0  # Scale factor for coordinate adjustment
        
        # Setup mouse callback
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 1200, 800)  # Set window size
        cv2.setMouseCallback(self.window_name, self.mouse_callback)
    
    def mouse_callback(self, event: int, x: int, y: int, flags: int, param) -> None:
        """
        Mouse callback function để xử lý click và drag
        
        Args:
            event: Mouse event type
            x, y: Mouse coordinates (trên display frame đã resize)
            flags: Mouse flags
            param: Additional parameters
        """
        # Điều chỉnh coordinates về frame gốc
        orig_x = int(x / self.scale_factor)
        orig_y = int(y / self.scale_factor)
        
        if event == cv2.EVENT_LBUTTONDOWN:
            self.drawing = True
            self.start_point = (orig_x, orig_y)
            self.end_point = (orig_x, orig_y)
        
        elif event == cv2.EVENT_MOUSEMOVE:
            if self.drawing:
                self.end_point = (orig_x, orig_y)
        
        elif event == cv2.EVENT_LBUTTONUP:
            self.drawing = False
            self.end_point = (orig_x, orig_y)
            # Lưu ROI coordinates
            if self.start_point and self.end_point:
                self.roi_coordinates = self.get_roi_coordinates()
    
    def get_roi_coordinates(self) -> Optional[Tuple[int, int, int, int]]:
        """
        Lấy tọa độ ROI từ start và end point
        
        Returns:
            Tuple[int, int, int, int]: (x1, y1, x2, y2) hoặc None
        """
        if not self.start_point or not self.end_point:
            return None
        
        x1 = min(self.start_point[0], self.end_point[0])
        y1 = min(self.start_point[1], self.end_point[1])
        x2 = max(self.start_point[0], self.end_point[0])
        y2 = max(self.start_point[1], self.end_point[1])
        
        # Đảm bảo ROI có kích thước hợp lệ
        if x2 - x1 > 10 and y2 - y1 > 10:
            return (x1, y1, x2, y2)
        
        return None
    
    def draw_roi_preview(self, frame: np.ndarray) -> np.ndarray:
        """
        Vẽ preview ROI trên frame
        
        Args:
            frame (np.ndarray): Frame để vẽ
            
        Returns:
            np.ndarray: Frame với ROI preview
        """
        display_frame = frame.copy()
        
        if self.start_point and self.end_point:
            # Vẽ rectangle preview với coordinates gốc
            cv2.rectangle(display_frame, self.start_point, self.end_point, (0, 255, 0), 2)
            
            # Hiển thị tọa độ
            if self.roi_coordinates:
                x1, y1, x2, y2 = self.roi_coordinates
                text = f"ROI: ({x1}, {y1}) to ({x2}, {y2})"
                cv2.putText(display_frame, text, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Hiển thị hướng dẫn và scale info
        instructions = [
            "Instructions:",
            "1. Click and drag to select ROI",
            "2. Press 'ENTER' to confirm",
            "3. Press 'r' to reset",
            "4. Press 'ESC' to cancel",
            f"Scale: {self.scale_factor:.2f}x"
        ]
        
        for i, instruction in enumerate(instructions):
            cv2.putText(display_frame, instruction, (10, 60 + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return display_frame
    
    def select_roi_from_video(self, video_path: str, frame_number: int = 0) -> Optional[Tuple[int, int, int, int]]:
        """
        Chọn ROI từ video bằng cách hiển thị frame và cho phép người dùng chọn
        
        Args:
            video_path (str): Đường dẫn đến video
            frame_number (int): Số frame để hiển thị (0 = frame đầu tiên)
            
        Returns:
            Tuple[int, int, int, int]: ROI coordinates (x1, y1, x2, y2) hoặc None
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Không thể mở video: {video_path}")
            return None
        
        # Đọc frame được chỉ định
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            print(f"Không thể đọc frame {frame_number} từ video")
            return None
        
        self.current_frame = frame
        
        print(f"\n=== ROI Selection Mode ===")
        print(f"Video: {video_path}")
        print(f"Frame: {frame_number}")
        print("Hướng dẫn:")
        print("- Click và drag để chọn vùng ROI")
        print("- Nhấn ENTER để xác nhận")
        print("- Nhấn 'r' để reset")
        print("- Nhấn ESC để hủy")
        
        while True:
            # Vẽ preview ROI
            display_frame = self.draw_roi_preview(frame)
            
            # Resize frame để hiển thị tốt hơn và lưu scale factor
            height, width = display_frame.shape[:2]
            if width > 1200:
                self.scale_factor = 1200 / width
                new_width = int(width * self.scale_factor)
                new_height = int(height * self.scale_factor)
                display_frame = cv2.resize(display_frame, (new_width, new_height))
            else:
                self.scale_factor = 1.0
            
            cv2.imshow(self.window_name, display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == 13:  # ENTER key
                if self.roi_coordinates:
                    x1, y1, x2, y2 = self.roi_coordinates
                    print(f"ROI đã chọn: ({x1}, {y1}, {x2}, {y2})")
                    cv2.destroyWindow(self.window_name)
                    return self.roi_coordinates
                else:
                    print("Vui lòng chọn vùng ROI trước khi xác nhận!")
            
            elif key == ord('r'):  # Reset
                self.start_point = None
                self.end_point = None
                self.roi_coordinates = None
                print("Đã reset ROI selection")
            
            elif key == 27:  # ESC key
                print("Đã hủy ROI selection")
                cv2.destroyWindow(self.window_name)
                return None
        
        cv2.destroyWindow(self.window_name)
        return None
    
    def select_roi_from_frame(self, frame: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
        """
        Chọn ROI từ frame cụ thể
        
        Args:
            frame (np.ndarray): Frame để chọn ROI
            
        Returns:
            Tuple[int, int, int, int]: ROI coordinates (x1, y1, x2, y2) hoặc None
        """
        self.current_frame = frame
        
        print("\n=== ROI Selection Mode ===")
        print("Hướng dẫn:")
        print("- Click và drag để chọn vùng ROI")
        print("- Nhấn ENTER để xác nhận")
        print("- Nhấn 'r' để reset")
        print("- Nhấn ESC để hủy")
        
        while True:
            # Vẽ preview ROI
            display_frame = self.draw_roi_preview(frame)
            
            # Resize frame để hiển thị tốt hơn và lưu scale factor
            height, width = display_frame.shape[:2]
            if width > 1200:
                self.scale_factor = 1200 / width
                new_width = int(width * self.scale_factor)
                new_height = int(height * self.scale_factor)
                display_frame = cv2.resize(display_frame, (new_width, new_height))
            else:
                self.scale_factor = 1.0
            
            cv2.imshow(self.window_name, display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == 13:  # ENTER key
                if self.roi_coordinates:
                    x1, y1, x2, y2 = self.roi_coordinates
                    print(f"ROI đã chọn: ({x1}, {y1}, {x2}, {y2})")
                    cv2.destroyWindow(self.window_name)
                    return self.roi_coordinates
                else:
                    print("Vui lòng chọn vùng ROI trước khi xác nhận!")
            
            elif key == ord('r'):  # Reset
                self.start_point = None
                self.end_point = None
                self.roi_coordinates = None
                print("Đã reset ROI selection")
            
            elif key == 27:  # ESC key
                print("Đã hủy ROI selection")
                cv2.destroyWindow(self.window_name)
                return None
        
        cv2.destroyWindow(self.window_name)
        return None


def select_roi_interactive(video_path: str, frame_number: int = 0) -> Optional[Tuple[int, int, int, int]]:
    """
    Hàm tiện ích để chọn ROI interactive từ video
    
    Args:
        video_path (str): Đường dẫn đến video
        frame_number (int): Số frame để hiển thị
        
    Returns:
        Tuple[int, int, int, int]: ROI coordinates hoặc None
    """
    selector = ROISelector()
    return selector.select_roi_from_video(video_path, frame_number)


def select_roi_from_frame(frame: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
    """
    Hàm tiện ích để chọn ROI từ frame
    
    Args:
        frame (np.ndarray): Frame để chọn ROI
        
    Returns:
        Tuple[int, int, int, int]: ROI coordinates hoặc None
    """
    selector = ROISelector()
    return selector.select_roi_from_frame(frame)
