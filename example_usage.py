#!/usr/bin/env python3
"""
Ví dụ sử dụng Traffic License Plate Detector
"""

import os
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils import load_config, resolve_path
from src.video_processor import VideoProcessor


def example_basic_usage():
    """Ví dụ sử dụng cơ bản"""
    print("=== VÍ DỤ SỬ DỤNG CƠ BẢN ===")
    
    # Đường dẫn video mẫu
    video_path = resolve_path("data/input/traffic_video.mp4")
    
    # Kiểm tra video có tồn tại không
    if not os.path.exists(video_path):
        print(f"Video không tồn tại: {video_path}")
        print("Vui lòng đặt video vào thư mục data/input/")
        return
    
    # Load cấu hình
    config = load_config(resolve_path("config/config.yaml"))
    
    # Tạo processor
    processor = VideoProcessor(config)
    
    # Xử lý video
    print(f"Bắt đầu xử lý video: {video_path}")
    processor.process_video(video_path)
    print("Xử lý hoàn tất!")


def example_custom_config():
    """Ví dụ sử dụng với cấu hình tùy chỉnh"""
    print("\n=== VÍ DỤ VỚI CẤU HÌNH TÙY CHỈNH ===")
    
    # Tạo cấu hình tùy chỉnh
    custom_config = {
        'roi': {
            'enabled': True,
            'x1': 200,
            'y1': 150,
            'x2': 1000,
            'y2': 700
        },
        'frame_sampling': {
            'skip_frames': 3  # Xử lý 1 frame mỗi 3 frames
        },
        'model': {
            'path': 'models/your_trained_model.pt',
            'confidence_threshold': 0.7,  # Ngưỡng cao hơn
            'iou_threshold': 0.5
        },
        'output': {
            'cropped_plates_dir': 'data/output/cropped_plates',
            'annotated_video_path': 'data/output/annotated_video.mp4',
            'plate_filename_prefix': 'custom_plate_',
            'plate_filename_counter_start': 1
        },
        'video': {
            'input_fps': 30,
            'output_fps': 30
        }
    }
    
    # Tạo processor với cấu hình tùy chỉnh
    processor = VideoProcessor(custom_config)
    
    video_path = resolve_path("data/input/traffic_video.mp4")
    if os.path.exists(video_path):
        print(f"Xử lý với cấu hình tùy chỉnh: {video_path}")
        processor.process_video(video_path)
    else:
        print(f"Video không tồn tại: {video_path}")


def example_batch_processing():
    """Ví dụ xử lý nhiều video"""
    print("\n=== VÍ DỤ XỬ LÝ NHIỀU VIDEO ===")
    
    # Danh sách video cần xử lý
    video_files = [
        "data/input/traffic_video_1.mp4",
        "data/input/traffic_video_2.mp4",
        "data/input/traffic_video_3.mp4"
    ]
    
    # Load cấu hình
    config = load_config(resolve_path("config/config.yaml"))
    
    # Tạo processor
    processor = VideoProcessor(config)
    
    # Xử lý từng video
    for i, video_path in enumerate(video_files, 1):
        if os.path.exists(video_path):
            print(f"Xử lý video {i}/{len(video_files)}: {video_path}")
            
            # Cập nhật đường dẫn output cho mỗi video
            config['output']['annotated_video_path'] = resolve_path(f"data/output/annotated_video_{i}.mp4")
            config['output']['cropped_plates_dir'] = resolve_path(f"data/output/cropped_plates_{i}")
            
            # Tạo thư mục output mới
            os.makedirs(config['output']['cropped_plates_dir'], exist_ok=True)
            
            # Xử lý video
            processor = VideoProcessor(config)
            processor.process_video(video_path)
        else:
            print(f"Video không tồn tại: {video_path}")


def main():
    """Hàm chính"""
    print("TRAFFIC LICENSE PLATE DETECTOR - VÍ DỤ SỬ DỤNG")
    print("=" * 60)
    
    # Chạy các ví dụ
    example_basic_usage()
    example_custom_config()
    example_batch_processing()
    
    print("\n=== HOÀN TẤT CÁC VÍ DỤ ===")
    print("Để chạy ứng dụng thực tế:")
    print("python main.py data/input/your_video.mp4")


if __name__ == "__main__":
    main()
