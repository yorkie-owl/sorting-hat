#!/usr/bin/env python3
"""
Aggressive Sorting Hat Cleaner
Remove ALL checkerboard/transparent background artifacts
"""
from PIL import Image
import numpy as np

def clean_sorting_hat(input_path, output_path):
    """
    Aggressively clean sorting hat by finding actual content
    """
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Find pixels that are actual content (not transparent, not near-white)
    # Content has either:
    # 1. High alpha AND some color (not white)
    # 2. OR significant color variance
    is_white_ish = (r > 200) & (g > 200) & (b > 200)
    has_color = ~is_white_ish & (a > 100)
    
    # Calculate color variance
    rgb_max = np.maximum(np.maximum(r, g), b)
    rgb_min = np.minimum(np.minimum(r, g), b)
    variance = rgb_max - rgb_min
    
    # Content mask: has color OR high variance
    content_mask = has_color | ((variance > 30) & (a > 50))
    
    # Find content bounds
    rows = np.any(content_mask, axis=1)
    cols = np.any(content_mask, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        print("✗ No content found")
        return
    
    row_min, row_max = np.where(rows)[0][[0, -1]]
    col_min, col_max = np.where(cols)[0][[0, -1]]
    
    print(f"Content bounds: rows {row_min}-{row_max}, cols {col_min}-{col_max}")
    
    # Create new alpha channel: only keep content pixels
    new_alpha = np.where(content_mask, a, 0)
    
    # Additional cleanup: remove semi-transparent pixels near edges
    # that are likely artifacts
    edge_threshold = 150
    new_alpha = np.where((new_alpha < edge_threshold) & is_white_ish, 0, new_alpha)
    
    data[:,:,3] = new_alpha
    
    # Crop to content with minimal padding
    padding = 5
    result = Image.fromarray(data, 'RGBA')
    result = result.crop((
        max(0, col_min - padding),
        max(0, row_min - padding),
        min(data.shape[1], col_max + padding),
        min(data.shape[0], row_max + padding)
    ))
    
    result.save(output_path, 'PNG')
    print(f"✓ Cleaned sorting hat: {result.size[0]}x{result.size[1]}px")

# Clean the sorting hat
hat_path = '/Users/yorkie/Desktop/AI游玩/分院帽/sorting_hat.png'
clean_sorting_hat(hat_path, hat_path)
