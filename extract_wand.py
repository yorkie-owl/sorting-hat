#!/usr/bin/env python3
"""
Wand Background Remover
Extract only the wand, remove all background scenery
"""
from PIL import Image
import numpy as np

def extract_wand_only(input_path, output_path):
    """
    Extract only the wand by removing background
    """
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Strategy: Find the wand (darker, brownish pixels) and remove everything else
    # Wand characteristics:
    # - Brown/dark colors (low brightness)
    # - OR golden/bright tip (high saturation yellow/gold)
    
    # Calculate brightness and saturation
    brightness = (r.astype(float) + g.astype(float) + b.astype(float)) / 3
    rgb_max = np.maximum(np.maximum(r, g), b).astype(float)
    rgb_min = np.minimum(np.minimum(r, g), b).astype(float)
    
    # Saturation
    saturation = np.where(rgb_max > 0, (rgb_max - rgb_min) / rgb_max, 0)
    
    # Wand pixels are either:
    # 1. Dark (brightness < 120) - the brown wood part
    # 2. OR high saturation warm colors (gold tip) - saturation > 0.3 and yellowish
    is_dark = brightness < 120
    is_golden = (saturation > 0.3) & (r > g) & (r > b * 1.2)  # Warm colors
    
    # Wand content
    is_wand = (is_dark | is_golden) & (a > 100)
    
    # Find wand bounds
    rows = np.any(is_wand, axis=1)
    cols = np.any(is_wand, axis=0)
    
    if not np.any(rows) or not np.any(cols):
        print("✗ No wand content found")
        return
    
    row_min, row_max = np.where(rows)[0][[0, -1]]
    col_min, col_max = np.where(cols)[0][[0, -1]]
    
    print(f"Wand bounds: rows {row_min}-{row_max}, cols {col_min}-{col_max}")
    
    # Create new alpha: only keep wand pixels
    new_alpha = np.where(is_wand, a, 0)
    data[:,:,3] = new_alpha
    
    # Crop to wand with minimal padding
    padding = 10
    result = Image.fromarray(data, 'RGBA')
    result = result.crop((
        max(0, col_min - padding),
        max(0, row_min - padding),
        min(data.shape[1], col_max + padding),
        min(data.shape[0], row_max + padding)
    ))
    
    result.save(output_path, 'PNG')
    print(f"✓ Extracted wand: {result.size[0]}x{result.size[1]}px")

# Clean the wand
wand_path = '/Users/yorkie/Desktop/AI游玩/分院帽/wand.png'
extract_wand_only(wand_path, wand_path)
