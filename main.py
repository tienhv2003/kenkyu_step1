#!/usr/bin/env python3
"""
Traffic License Plate Detector - Main Application

This application processes traffic videos to detect and extract license plates
using a trained YOLO model.

Usage:
    python main.py <input_video_path>

Example:
    python main.py data/input/traffic_video.mp4
"""

import sys
import os
import argparse
from pathlib import Path

# Add src directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils import load_config, ensure_directory_exists
from src.video_processor import VideoProcessor


def main():
    """
    Main application entry point
    """
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Traffic License Plate Detector",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py data/input/traffic_video.mp4
    python main.py --config config/custom_config.yaml data/input/traffic_video.mp4
        """
    )
    
    parser.add_argument(
        'input_video',
        help='Path to input video file'
    )
    
    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='Path to configuration file (default: config/config.yaml)'
    )
    
    parser.add_argument(
        '--interactive-roi',
        action='store_true',
        help='Enable interactive ROI selection from video'
    )
    
    parser.add_argument(
        '--roi-frame',
        type=int,
        default=0,
        help='Frame number to use for ROI selection (default: 0)'
    )
    
    args = parser.parse_args()
    
    # Validate input video
    if not os.path.exists(args.input_video):
        print(f"Error: Input video file not found: {args.input_video}")
        sys.exit(1)
    
    # Validate config file
    if not os.path.exists(args.config):
        print(f"Error: Configuration file not found: {args.config}")
        sys.exit(1)
    
    try:
        # Load configuration
        print(f"Loading configuration from: {args.config}")
        config = load_config(args.config)
        
        # Enable interactive ROI selection if requested
        if args.interactive_roi:
            config['roi']['interactive_selection'] = True
            print("Interactive ROI selection enabled")
        
        # Validate model path
        model_path = config['model']['path']
        if not os.path.exists(model_path):
            print(f"Error: Model file not found: {model_path}")
            print("Please place your trained YOLO model (.pt file) in the models/ directory")
            print("and update the model path in the configuration file.")
            sys.exit(1)
        
        # Ensure output directories exist
        ensure_directory_exists(config['output']['cropped_plates_dir'])
        
        # Create output directory for annotated video
        output_video_dir = os.path.dirname(config['output']['annotated_video_path'])
        ensure_directory_exists(output_video_dir)
        
        # Initialize and run video processor
        print("Initializing video processor...")
        processor = VideoProcessor(config)
        
        # Setup interactive ROI if enabled
        if config['roi'].get('interactive_selection', False):
            print("\nSetting up ROI interactively...")
            roi_success = processor.setup_roi_interactive(args.input_video, args.roi_frame)
            
            if not roi_success:
                print("Failed to setup ROI. Exiting...")
                sys.exit(1)
        
        print(f"Starting video processing: {args.input_video}")
        processor.process_video(args.input_video)
        
        print("Video processing completed successfully!")
        
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
