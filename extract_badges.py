#!/usr/bin/env python3
"""
Badge Shape Extractor
Crops badges to their actual shield/circular shape by finding the content bounds
"""
from PIL import Image
import numpy as np
import os

def extract_badge_shape(input_path, output_path):
    """
    Extract only the badge shape by finding content boundaries
    and creating a tight crop with transparent background
    """
    # Open image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    # Get alpha channel
    alpha = data[:,:,3]
    
    # Find non-transparent pixels
    rows = np.any(alpha > 10, axis=1)
    cols = np.any(alpha > 10, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        print(f"✗ No content found in {os.path.basename(input_path)}")
        return
    
    # Get bounding box
    row_min, row_max = np.where(rows)[0][[0, -1]]
    col_min, col_max = np.where(cols)[0][[0, -1]]
    
    # Add small padding
    padding = 20
    row_min = max(0, row_min - padding)
    row_max = min(data.shape[0], row_max + padding)
    col_min = max(0, col_min - padding)
    col_max = min(data.shape[1], col_max + padding)
    
    # Crop to content
    cropped_data = data[row_min:row_max, col_min:col_max]
    
    # Create circular mask for even cleaner edges
    h, w = cropped_data.shape[:2]
    center_y, center_x = h // 2, w // 2
    radius = min(center_y, center_x)
    
    Y, X = np.ogrid[:h, :w]
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    
    # Soft edge mask
    mask = np.clip(255 * (1 - (dist_from_center - radius + 30) / 30), 0, 255).astype(np.uint8)
    
    # Apply mask to alpha channel
    cropped_data[:,:,3] = np.minimum(cropped_data[:,:,3], mask)
    
    # Save result
    result = Image.fromarray(cropped_data, 'RGBA')
    result.save(output_path, 'PNG')
    print(f"✓ Extracted shape from {os.path.basename(input_path)} ({w}x{h}px)")

# Badge directory
badge_dir = '/Users/yorkie/Desktop/AI游玩/分院帽'

# Process all badge files
badges = [
    'gryffindor_badge.png',
    'slytherin_badge.png',
    'ravenclaw_badge.png',
    'hufflepuff_badge.png'
]

print("Extracting badge shapes...")
for badge in badges:
    input_path = os.path.join(badge_dir, badge)
    output_path = os.path.join(badge_dir, badge)  # Overwrite
    
    if os.path.exists(input_path):
        extract_badge_shape(input_path, output_path)
    else:
        print(f"✗ File not found: {badge}")

print("\n✓ All badges processed!")
