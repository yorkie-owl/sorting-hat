#!/usr/bin/env python3
"""
Ultra-Aggressive Badge Cleaner
Find actual colored content and mask everything else
"""
from PIL import Image, ImageDraw
import numpy as np
import os

def ultra_clean_badge(input_path, output_path):
    """
    Find the actual colored badge content and remove everything else
    """
    # Open image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Find pixels that are:
    # 1. Not transparent (alpha > 200)
    # 2. Not white/light gray (at least one channel < 200)
    # 3. Have sufficient color variance
    content_mask = (a > 200) & ((r < 200) | (g < 200) | (b < 200))
    
    # Also check for colorful pixels (high saturation)
    rgb_max = np.maximum(np.maximum(r, g), b)
    rgb_min = np.minimum(np.minimum(r, g), b)
    saturation = np.where(rgb_max > 0, (rgb_max - rgb_min) / rgb_max, 0)
    
    # Pixels with high saturation or dark value are content
    content_mask = content_mask | ((saturation > 0.15) & (a > 200))
    
    # Find content bounds
    rows = np.any(content_mask, axis=1)
    cols = np.any(content_mask, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        print(f"✗ No content found in {os.path.basename(input_path)}")
        return
    
    row_min, row_max = np.where(rows)[0][[0, -1]]
    col_min, col_max = np.where(cols)[0][[0, -1]]
    
    # Calculate center
    center_y = (row_min + row_max) // 2
    center_x = (col_min + col_max) // 2
    
    # Use the smaller dimension for radius
    radius = min(
        row_max - center_y,
        center_y - row_min,
        col_max - center_x,
        center_x - col_min
    )
    
    # Reduce radius to avoid edge artifacts
    radius = int(radius * 0.96)
    
    # Create smooth circular mask with anti-aliasing
    h, w = data.shape[:2]
    Y, X = np.ogrid[:h, :w]
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    
    # Smooth edge (5 pixel feather)
    smooth_mask = np.clip(255 * (1 - (dist_from_center - radius + 5) / 5), 0, 255).astype(np.uint8)
    
    # Apply mask to alpha
    new_alpha = np.minimum(a, smooth_mask)
    data[:,:,3] = new_alpha
    
    # Tight crop with minimal padding
    padding = 10
    crop_box = (
        max(0, center_x - radius - padding),
        max(0, center_y - radius - padding),
        min(w, center_x + radius + padding),
        min(h, center_y + radius + padding)
    )
    
    result = Image.fromarray(data, 'RGBA')
    result = result.crop(crop_box)
    
    # Final size report
    print(f"✓ Ultra-cleaned {os.path.basename(input_path)} (radius: {radius}px)")
    
    result.save(output_path, 'PNG')

# Process badges
badge_dir = '/Users/yorkie/Desktop/AI游玩/分院帽'

badges = [
    'slytherin_badge.png',
    'ravenclaw_badge.png',
    'hufflepuff_badge.png'
]

print("Ultra-cleaning badges based on actual content...")
for badge in badges:
    input_path = os.path.join(badge_dir, badge)
    if os.path.exists(input_path):
        ultra_clean_badge(input_path, input_path)
    else:
        print(f"✗ Not found: {badge}")

print("\n✓ Done! All badges should now be clean.")
