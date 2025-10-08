"""
Utility functions for the Traffic License Plate Detector
"""

import os
import yaml
from typing import Dict, Any


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from YAML file
    
    Args:
        config_path (str): Path to the configuration file
        
    Returns:
        Dict[str, Any]: Configuration dictionary
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        return config
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML configuration: {e}")


def ensure_directory_exists(directory_path: str) -> None:
    """
    Ensure that a directory exists, create it if it doesn't
    
    Args:
        directory_path (str): Path to the directory
    """
    os.makedirs(directory_path, exist_ok=True)


def validate_roi_coordinates(x1: int, y1: int, x2: int, y2: int) -> bool:
    """
    Validate ROI coordinates
    
    Args:
        x1, y1, x2, y2 (int): ROI coordinates
        
    Returns:
        bool: True if coordinates are valid
    """
    return x1 < x2 and y1 < y2 and x1 >= 0 and y1 >= 0


def format_confidence(confidence: float) -> str:
    """
    Format confidence score for display
    
    Args:
        confidence (float): Confidence score
        
    Returns:
        str: Formatted confidence string
    """
    return f"{confidence:.2f}"
