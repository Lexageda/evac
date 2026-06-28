"""
Run this once to fix your Tinkercad SVG so it loads in the browser.
Usage:  python fix_map.py
"""
import re, os, sys

SVG_PATH = os.path.join(os.path.dirname(__file__), "static", "map.svg")

if not os.path.exists(SVG_PATH):
    print("ERROR: static/map.svg not found. Make sure the file is there first.")
    sys.exit(1)

with open(SVG_PATH, "r", encoding="utf-8") as f:
    content = f.read()

original = content

# 1. Remove mm units from width/height, keep numeric value only
content = re.sub(r'width="([\d.\-]+)mm"',  r'width="100%"',  content)
content = re.sub(r'height="([\d.\-]+)mm"', r'height="100%"', content)

# 2. Add preserveAspectRatio so it scales nicely and centers
if 'preserveAspectRatio' not in content:
    content = content.replace('<svg ', '<svg preserveAspectRatio="xMidYMid meet" ', 1)

# 3. Add style to make it fill its container
if 'style=' not in content[:200]:
    content = content.replace('<svg ', '<svg style="display:block;width:100%;height:100%;" ', 1)

with open(SVG_PATH, "w", encoding="utf-8") as f:
    f.write(content)

if content != original:
    print("✅ map.svg fixed successfully! Restart Flask and refresh the student page.")
else:
    print("ℹ️  No changes needed — map.svg already looks correct.")
