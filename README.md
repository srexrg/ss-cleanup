# Screenshot Organizer

You know that moment when you realize your Downloads folder has 500+ random screenshots and you have absolutely no idea what any of them are? Yeah. That was me. So instead of, I dunno, actually doing something productive on a fine day, I built this.

## What Is This?

A Python script that looks at your screenshots and automatically sorts them into folders based on what's actually in them.

It uses Claude to understand each screenshot and dump it into the right category:
- **code_snippet** — Terminal, IDE, code blocks
- **ui_design** — App mockups, design stuff, interfaces 
- **diagram** — Flowcharts, architecture drawings, whatever
- **monkeytype** — Typing test screenshots (yes, I have a lot of these)
- **tutorial** — Step-by-step guides, educational content
- **documentation** — Docs, README files, specs
- **error_debugging** — Error messages, stack traces, browser console disasters
- **meme_or_funny** — Funny stuff, memes, whatever made you screenshot
- **social_media** — Twitter, Reddit, TikTok, all that jazz
- **misc** — Everything else that doesn't fit

## How to Use

### Setup

```bash
# Install dependencies (uses uv for speed)
uv sync

# Make sure you have ANTHROPIC_API_KEY set
export ANTHROPIC_API_KEY=your_key_here
```

### Run It

```bash
python organize_screenshots.py
```

It'll ask if you want **test mode** (try it on a few images first) or **full mode** (go all in and organize everything).

Test mode is smart — you specify how many images to test with, so you can see if it's doing what you expect before unleashing it on all 500 screenshots.

## What Actually Happens

1. Creates category folders in your home directory
2. Looks at each screenshot
3. Asks Claude "what is this?" and gets back a category
4. Moves the file to the right folder
5. Handles duplicates automatically (adds numbers to filenames if needed)
6. Saves a detailed log so you can see what went where

## Features

- **Respects existing files** — Won't overwrite anything. If a file exists, it renames the new one
- **Test mode** — Process a small batch first before going full throttle
- **Detailed logging** — Knows exactly what it sorted into where

## Requirements

- Python 3.14+
- Anthropic API key

## The Fine Print

If something weird happens, check stderr — errors get logged there and the summary at the end tells you exactly how many got moved vs total found.
---

PS: Thanks to Claude's random free credits program so that i could use the API.
