#!/usr/bin/env python3
"""
Badge Background Remover
Removes white background from Hogwarts house badge PNGs
"""
from PIL import Image
import numpy as np
import os

def remove_white_background(input_path, output_path, threshold=240):
    """
    Remove white background from image and make it transparent
    
    Args:
        input_path: Path to input PNG
        output_path: Path to save output PNG
        threshold: Pixel value above which to consider as white (0-255)
    """
    # Open image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    # Get RGB channels
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Create mask: white pixels (all RGB > threshold)
    white_areas = (r > threshold) & (g > threshold) & (b > threshold)
    
    # Set alpha to 0 for white areas
    data[:,:,3] = np.where(white_areas, 0, a)
    
    # Save result
    result = Image.fromarray(data, 'RGBA')
    result.save(output_path, 'PNG')
    print(f"✓ Processed {os.path.basename(input_path)} -> {os.path.basename(output_path)}")

# Badge directory
badge_dir = '/Users/yorkie/Desktop/AI游玩/分院帽'

# Process all badge files
badges = [
    'gryffindor_badge.png',
    'slytherin_badge.png',
    'ravenclaw_badge.png',
    'hufflepuff_badge.png'
]

print("Removing white backgrounds from badges...")
for badge in badges:
    input_path = os.path.join(badge_dir, badge)
    output_path = os.path.join(badge_dir, badge)  # Overwrite original
    
    if os.path.exists(input_path):
        remove_white_background(input_path, output_path, threshold=230)
    else:
        print(f"✗ File not found: {badge}")

print("\n✓ All badges processed!")
