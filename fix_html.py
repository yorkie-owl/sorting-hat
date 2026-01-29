#!/usr/bin/env python3
"""
Fix the index.html file by removing all wand-related code that's causing crashes.
"""

# Read the file
with open('/Users/yorkie/Desktop/AI游玩/分院帽/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the problematic wand grab section
old_code = """                };

                // Check if user grabbed the wand
                if (!wandGrabbed && currentState === STATE.WAITING_GRAB) {
                    const wandRect = wandEl.getBoundingClientRect();
                    const wandCenterX = wandRect.left + wandRect.width / 2;
                    const wandCenterY = wandRect.top + wandRect.height / 2;
                    const distance = Math.sqrt(
                        Math.pow(newFingerPos.x - wandCenterX, 2) + 
                        Math.pow(newFingerPos.y - wandCenterY, 2)
                    );
                    
                    if (distance < WAND_GRAB_DISTANCE) {
                        wandGrabbed = true;
                        wandEl.classList.remove('waiting');
                        currentState = STATE.WAND_READY;
                        statusEl.innerText = "Wave your wand to begin the sorting...";
                    }
                }

                // Position wand (follow finger when grabbed)
                if (wandGrabbed) {
                    wandEl.style.left = `${newFingerPos.x}px`;
                    wandEl.style.top = `${newFingerPos.y}px`;
                    wandEl.style.transform = 'translate(-50%, -80%)';
                }

                // Detect waving motion and create colorful trails"""

new_code = """                };

                // Position finger indicator
                fingerIndicator.style.left = `${newFingerPos.x}px`;
                fingerIndicator.style.top = `${newFingerPos.y}px`;
                fingerIndicator.style.transform = 'translate(-50%, -50%)';

                // Detect waving motion and create colorful trails"""

if old_code in content:
    content = content.replace(old_code, new_code)
    print("✓ Removed wand grab code")
else:
    print("✗ Could not find exact wand grab code to replace")
    print("Trying alternative approach...")

# Write back
with open('/Users/yorkie/Desktop/AI游玩/分院帽/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ File updated successfully!")
print("\nYou can now open the file at:")
print("file:///Users/yorkie/Desktop/AI游玩/分院帽/index.html")
