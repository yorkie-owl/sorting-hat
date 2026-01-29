#!/usr/bin/env python3
"""
Aggressive Badge Cleaner - Remove ALL outer transparent areas
"""
from PIL import Image, ImageDraw
import numpy as np
import os

def clean_badge_aggressively(input_path, output_path):
    """
    Aggressively clean badge by:
    1. Finding the actual content circle
    2. Creating a perfect circular mask
    3. Removing everything outside
    """
    # Open image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    # Get alpha channel
    alpha = data[:,:,3]
    
    # Find content bounds
    rows = np.any(alpha > 30, axis=1)
    cols = np.any(alpha > 30, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        print(f"✗ No content in {os.path.basename(input_path)}")
        return
    
    row_min, row_max = np.where(rows)[0][[0, -1]]
    col_min, col_max = np.where(cols)[0][[0, -1]]
    
    # Calculate center and radius
    center_y = (row_min + row_max) // 2
    center_x = (col_min + col_max) // 2
    radius = min(row_max - center_y, center_y - row_min, 
                 col_max - center_x, center_x - col_min)
    
    # Reduce radius slightly to avoid edge artifacts
    radius = int(radius * 0.98)
    
    # Create circular mask
    mask = Image.new('L', (data.shape[1], data.shape[0]), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse(
        [(center_x - radius, center_y - radius),
         (center_x + radius, center_y + radius)],
        fill=255
    )
    
    # Apply mask
    result = Image.fromarray(data, 'RGBA')
    result.putalpha(mask)
    
    # Crop to content with padding
    padding = 50
    crop_box = (
        max(0, center_x - radius - padding),
        max(0, center_y - radius - padding),
        min(data.shape[1], center_x + radius + padding),
        min(data.shape[0], center_y + radius + padding)
    )
    result = result.crop(crop_box)
    
    result.save(output_path, 'PNG')
    print(f"✓ Cleaned {os.path.basename(input_path)}")

# Process badges
badge_dir = '/Users/yorkie/Desktop/AI游玩/分院帽'

# Only process the three that need fixing
badges_to_fix = [
    'slytherin_badge.png',
    'ravenclaw_badge.png',
    'hufflepuff_badge.png'
]

print("Cleaning badges to match Gryffindor style...")
for badge in badges_to_fix:
    input_path = os.path.join(badge_dir, badge)
    if os.path.exists(input_path):
        clean_badge_aggressively(input_path, input_path)
    else:
        print(f"✗ Not found: {badge}")

print("\n✓ All badges cleaned!")
