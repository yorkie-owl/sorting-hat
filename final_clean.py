#!/usr/bin/env python3
"""
Final Badge Fixer + Asset Cleaner
Fix remaining badges and clean sorting hat + wand
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import os

def final_badge_fix(input_path, output_path):
    """
    Most aggressive approach: find the circular badge and mask everything else
    """
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Find colored content (not white, not transparent)
    # White pixels: all RGB > 220
    is_white = (r > 220) & (g > 220) & (b > 220)
    is_colored = (~is_white) & (a > 150)
    
    # Find center of colored pixels
    y_coords, x_coords = np.where(is_colored)
    if len(x_coords) == 0:
        print(f"✗ No colored content in {os.path.basename(input_path)}")
        return
    
    center_x = int(np.mean(x_coords))
    center_y = int(np.mean(y_coords))
    
    # Find radius (distance from center to edge of colored content)
    distances = np.sqrt((x_coords - center_x)**2 + (y_coords - center_y)**2)
    radius = int(np.percentile(distances, 95))  # 95th percentile to avoid outliers
    
    # Reduce radius slightly
    radius = int(radius * 0.94)
    
    print(f"  Center: ({center_x}, {center_y}), Radius: {radius}px")
    
    # Create perfect circular mask
    h, w = data.shape[:2]
    Y, X = np.ogrid[:h, :w]
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    
    # Smooth feathered edge
    feather = 3
    mask = np.clip(255 * (1 - (dist_from_center - radius + feather) / feather), 0, 255).astype(np.uint8)
    
    # Apply mask
    data[:,:,3] = np.minimum(a, mask)
    
    # Tight crop
    padding = 5
    result = Image.fromarray(data, 'RGBA')
    result = result.crop((
        max(0, center_x - radius - padding),
        max(0, center_y - radius - padding),
        min(w, center_x + radius + padding),
        min(h, center_y + radius + padding)
    ))
    
    result.save(output_path, 'PNG')
    print(f"✓ Fixed {os.path.basename(input_path)}")

def clean_asset(input_path, output_path, name="asset"):
    """
    Clean any asset by removing white/transparent backgrounds
    """
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    r, g, b, a = data[:,:,0], data[:,:,1], data[:,:,2], data[:,:,3]
    
    # Remove white pixels
    is_white = (r > 230) & (g > 230) & (b > 230)
    data[:,:,3] = np.where(is_white, 0, a)
    
    # Find content bounds
    alpha = data[:,:,3]
    rows = np.any(alpha > 20, axis=1)
    cols = np.any(alpha > 20, axis=0)
    
    if np.any(rows) and np.any(cols):
        row_min, row_max = np.where(rows)[0][[0, -1]]
        col_min, col_max = np.where(cols)[0][[0, -1]]
        
        # Crop with small padding
        padding = 10
        result = Image.fromarray(data, 'RGBA')
        result = result.crop((
            max(0, col_min - padding),
            max(0, row_min - padding),
            min(data.shape[1], col_max + padding),
            min(data.shape[0], row_max + padding)
        ))
        
        result.save(output_path, 'PNG')
        print(f"✓ Cleaned {name}")
    else:
        print(f"✗ No content in {name}")

badge_dir = '/Users/yorkie/Desktop/AI游玩/分院帽'

# Fix problematic badges
print("Fixing remaining badges...")
for badge in ['slytherin_badge.png', 'hufflepuff_badge.png']:
    path = os.path.join(badge_dir, badge)
    if os.path.exists(path):
        final_badge_fix(path, path)

# Clean sorting hat
print("\nCleaning sorting hat...")
hat_path = os.path.join(badge_dir, 'sorting_hat.png')
if os.path.exists(hat_path):
    clean_asset(hat_path, hat_path, "sorting_hat.png")

# Clean wand if exists
print("\nCleaning wand...")
wand_path = os.path.join(badge_dir, 'wand.png')
if os.path.exists(wand_path):
    clean_asset(wand_path, wand_path, "wand.png")
else:
    print("  wand.png not found")

print("\n✓ All assets processed!")
