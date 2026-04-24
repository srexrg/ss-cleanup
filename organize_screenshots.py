#!/usr/bin/env python3

import os
import base64
import json
import sys
from pathlib import Path
from anthropic import Anthropic

SCREENSHOTS_DIR = Path.home()
OUTPUT_DIR = SCREENSHOTS_DIR
LOG_FILE = Path.home() 

client = Anthropic()

def encode_image(image_path: str) -> str:
    """Encode image to base64."""
    with open(image_path, "rb") as image_file:
        return base64.standard_b64encode(image_file.read()).decode("utf-8")

def get_image_category(image_path: str) -> str:
    """
    Ask Claude to categorize an image based on its content.
    Returns a folder category name.
    """
    try:
        # Encode image
        image_data = encode_image(image_path)
        file_ext = Path(image_path).suffix.lower()

        # Map extension to media type
        media_type_map = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp"
        }
        media_type = media_type_map.get(file_ext, "image/png")


        message = client.messages.create(
            model="claude-haiku-4-5-20251001", 
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Look at this screenshot and categorize it into ONE of these categories based on CONTENT:

PRIORITY: If you see the text "kalvium" anywhere in the image, use "kalvium" category.

Categories:
- code_snippet: Shows code, terminal, IDE, or programming-related content
- ui_design: UI mockups, design screenshots, app interfaces
- diagram: Flowcharts, diagrams, technical drawings, charts
- monkeytype: Typing test results, monkeytype interface
- tutorial: Step-by-step guides, tutorials, educational content
- documentation: Docs, README, specifications
- error_debugging: Error messages, bug reports, browser console, stack traces
- meme_or_funny: Memes, funny content, entertainment
- social_media: Twitter, Reddit, Instagram, TikTok, etc
- misc: Anything else that doesn't fit above

Respond with ONLY the category name (e.g., "code_snippet"), nothing else."""
                        }
                    ],
                }
            ],
        )

        category = message.content[0].text.strip().lower()
        category = category.replace("_or_", "_").replace(" ", "_")
        return category
    except Exception as e:
        print(f"Error processing {image_path}: {e}", file=sys.stderr)
        return "uncategorized"

def create_folders(output_dir: Path):
    """Create category folders."""
    categories = [
        "code_snippet",
        "ui_design",
        "diagram",
        "monkeytype",
        "tutorial",
        "documentation",
        "meme_or_funny",
        "social_media",
        "error_debugging",
        "misc",
        "uncategorized"
    ]

    for category in categories:
        folder_path = output_dir / category
        folder_path.mkdir(exist_ok=True)

def organize_screenshots(limit: int = None):
    """Main function to organize all screenshots.

    Args:
        limit: If set, only process this many images (for testing)
    """
    if not SCREENSHOTS_DIR.exists():
        print(f"Error: Screenshots directory not found: {SCREENSHOTS_DIR}")
        sys.exit(1)

    print(f" Creating category folders...")
    create_folders(OUTPUT_DIR)

    # Get all image files
    image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
    image_files = [f for f in SCREENSHOTS_DIR.glob('*')
                   if f.is_file() and f.suffix.lower() in image_extensions]

    if limit:
        image_files = image_files[:limit]
        print(f"TEST MODE: Processing only {limit} images\n")

    total = len(image_files)
    print(f"📸 Found {total} images to organize\n")

    # Track results
    results = {}
    moved_count = 0

    # Process each image
    for idx, image_path in enumerate(image_files, 1):
        filename = image_path.name

        # Get category
        print(f"[{idx}/{total}] Analyzing {filename[:50]}...", end=" ", flush=True)
        category = get_image_category(str(image_path))
        print(f"→ {category}")

        # Move file to category folder
        dest_folder = OUTPUT_DIR / category
        dest_path = dest_folder / filename

        try:
            # Avoid overwriting
            if dest_path.exists():
                stem = dest_path.stem
                suffix = dest_path.suffix
                counter = 1
                while dest_path.exists():
                    dest_path = dest_folder / f"{stem}_{counter}{suffix}"
                    counter += 1

            image_path.rename(dest_path)
            moved_count += 1

            if category not in results:
                results[category] = []
            results[category].append(filename)
        except Exception as e:
            print(f"  ❌ Failed to move: {e}", file=sys.stderr)

    print(f"\n Organization complete!")
    print(f"Moved: {moved_count}/{total} images\n")
    print("📊 Summary:")
    for category in sorted(results.keys()):
        count = len(results[category])
        print(f"  {category}: {count} images")

    # Save detailed log
    log_data = {
        "total_processed": moved_count,
        "total_found": total,
        "categories": results
    }

    with open(LOG_FILE, 'w') as f:
        json.dump(log_data, f, indent=2)

    print(f"\n📝 Detailed log saved to: {LOG_FILE}")

if __name__ == "__main__":
    print("Screenshot Organizer\n")
    print(f"Source: {SCREENSHOTS_DIR}")
    print(f"Output: {OUTPUT_DIR}\n")

    # Ask if user wants to test first
    mode = input("Run mode? (test/full) [default: test]: ").strip().lower() or "test"

    if mode == "test":
        print("\n📝 Test mode with Haiku :")
        limit_str = input("How many images to test? (default: 20): ").strip() or "20"
        try:
            limit = int(limit_str)
        except ValueError:
            limit = 20
        organize_screenshots(limit=limit)
    elif mode == "full":
        confirm = input("Process ALL images with Haiku? (y/n): ").strip().lower()
        if confirm == 'y':
            organize_screenshots()
        else:
            print("Cancelled.")
            sys.exit(0)
    else:
        print("Invalid mode. Cancelled.")
        sys.exit(0)
