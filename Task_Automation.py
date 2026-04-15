"""
Task Automation with Python Scripts
====================================
Three automation tasks in one menu-driven program:
  1. Move all .jpg files from a source folder to a destination folder.
  2. Extract all email addresses from a .txt file and save them.
  3. Scrape the <title> of a fixed webpage and save it.

Key Concepts: os, shutil, re, requests, file handling
"""

import os
import re
import shutil
from datetime import datetime

# ── Optional: requests (needed only for Task 3) ──────────────────────────────
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 1 — Move all .jpg files from one folder to another
# ═════════════════════════════════════════════════════════════════════════════

def task_move_jpg_files() -> None:
    """Move every .jpg / .jpeg file from source folder → destination folder."""
    print("\n" + "─" * 56)
    print("  📁  TASK 1 : Move .jpg Files to a New Folder")
    print("─" * 56)

    source = input("\n  Enter SOURCE folder path: ").strip()
    if not os.path.isdir(source):
        print(f"  ❌  Source folder not found: '{source}'")
        return

    dest = input("  Enter DESTINATION folder path (created if missing): ").strip()

    # Create destination if it does not exist
    os.makedirs(dest, exist_ok=True)

    # Find all .jpg / .jpeg files (case-insensitive)
    jpg_files = [
        f for f in os.listdir(source)
        if f.lower().endswith((".jpg", ".jpeg"))
        and os.path.isfile(os.path.join(source, f))
    ]

    if not jpg_files:
        print(f"\n  ⚠  No .jpg / .jpeg files found in '{source}'.")
        return

    print(f"\n  Found {len(jpg_files)} file(s). Moving now...\n")
    moved, skipped = [], []

    for filename in jpg_files:
        src_path  = os.path.join(source, filename)
        dest_path = os.path.join(dest, filename)

        # Handle name collision — append _copy_N suffix
        if os.path.exists(dest_path):
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(dest, f"{base}_copy_{counter}{ext}")
                counter += 1
            skipped.append(filename)

        shutil.move(src_path, dest_path)
        moved.append(os.path.basename(dest_path))
        print(f"  ✅  Moved : {filename}  →  {os.path.basename(dest_path)}")

    # Summary
    print(f"\n  ── Summary ──────────────────────────────────")
    print(f"  Total moved   : {len(moved)}")
    if skipped:
        print(f"  Renamed (dup) : {len(skipped)}")
    print(f"  Destination   : {os.path.abspath(dest)}")

    # Save log
    log_path = os.path.join(dest, f"move_log_{TIMESTAMP}.txt")
    with open(log_path, "w") as log:
        log.write(f"Move Log — {datetime.now()}\n")
        log.write(f"Source      : {os.path.abspath(source)}\n")
        log.write(f"Destination : {os.path.abspath(dest)}\n\n")
        for name in moved:
            log.write(f"  {name}\n")
        log.write(f"\nTotal files moved: {len(moved)}\n")

    print(f"  Log saved     : {log_path}\n")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 2 — Extract email addresses from a .txt file
# ═════════════════════════════════════════════════════════════════════════════

# RFC-5322-inspired pattern — handles most real-world emails
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)


def task_extract_emails() -> None:
    """Read a .txt file, find all emails, save unique sorted list to output."""
    print("\n" + "─" * 56)
    print("  📧  TASK 2 : Extract Email Addresses from .txt File")
    print("─" * 56)

    input_path = input("\n  Enter path to INPUT .txt file: ").strip()
    if not os.path.isfile(input_path):
        print(f"  ❌  File not found: '{input_path}'")
        return
    if not input_path.lower().endswith(".txt"):
        print("  ⚠  Warning: file does not have a .txt extension. Proceeding anyway.")

    with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    emails_found = EMAIL_PATTERN.findall(content)

    if not emails_found:
        print("\n  ⚠  No email addresses found in the file.")
        return

    # Deduplicate and sort
    unique_emails = sorted(set(e.lower() for e in emails_found))
    duplicates    = len(emails_found) - len(unique_emails)

    # Output file path
    base_dir   = os.path.dirname(os.path.abspath(input_path))
    output_path = os.path.join(base_dir, f"extracted_emails_{TIMESTAMP}.txt")

    with open(output_path, "w", encoding="utf-8") as out:
        out.write(f"Extracted Emails — {datetime.now()}\n")
        out.write(f"Source file : {os.path.abspath(input_path)}\n")
        out.write(f"Total found : {len(emails_found)}  |  Unique: {len(unique_emails)}\n")
        out.write("─" * 44 + "\n\n")
        for email in unique_emails:
            out.write(email + "\n")

    print(f"\n  ── Results ──────────────────────────────────")
    print(f"  Total matches : {len(emails_found)}")
    print(f"  Unique emails : {len(unique_emails)}")
    if duplicates:
        print(f"  Duplicates    : {duplicates} (removed)")
    print(f"\n  First 10 emails found:")
    for e in unique_emails[:10]:
        print(f"    • {e}")
    if len(unique_emails) > 10:
        print(f"    ... and {len(unique_emails) - 10} more.")

    print(f"\n  💾  Saved to : {output_path}\n")


# ═════════════════════════════════════════════════════════════════════════════
#  TASK 3 — Scrape <title> from a fixed webpage
# ═════════════════════════════════════════════════════════════════════════════

TARGET_URL = "https://example.com"   # fixed URL for this task

# Minimal HTML <title> extractor — no external parser needed
TITLE_PATTERN = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def task_scrape_title() -> None:
    """Fetch TARGET_URL, extract its <title>, and save it to a .txt file."""
    print("\n" + "─" * 56)
    print("  🌐  TASK 3 : Scrape Webpage Title & Save")
    print("─" * 56)
    print(f"\n  Target URL : {TARGET_URL}")

    if not REQUESTS_AVAILABLE:
        print("\n  ❌  'requests' library is not installed.")
        print("      Run:  pip install requests")
        return

    print("  Fetching page...", end=" ", flush=True)
    try:
        response = requests.get(TARGET_URL, timeout=10)
        response.raise_for_status()
        print("✅  Done!")
    except requests.exceptions.ConnectionError:
        print(f"\n  ❌  Could not connect to {TARGET_URL}. Check your internet connection.")
        return
    except requests.exceptions.Timeout:
        print(f"\n  ❌  Request timed out after 10 seconds.")
        return
    except requests.exceptions.HTTPError as e:
        print(f"\n  ❌  HTTP error: {e}")
        return

    html = response.text

    # Extract title
    match = TITLE_PATTERN.search(html)
    title = match.group(1).strip() if match else "(No <title> tag found)"

    print(f"\n  ── Result ───────────────────────────────────")
    print(f"  URL        : {TARGET_URL}")
    print(f"  HTTP status: {response.status_code}")
    print(f"  Page title : {title}")

    # Save to file
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               f"scraped_title_{TIMESTAMP}.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Web Scrape Result — {datetime.now()}\n")
        f.write("─" * 44 + "\n")
        f.write(f"URL        : {TARGET_URL}\n")
        f.write(f"HTTP Status: {response.status_code}\n")
        f.write(f"Page Title : {title}\n")

    print(f"\n  💾  Saved to : {output_path}\n")


# ═════════════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ═════════════════════════════════════════════════════════════════════════════

MENU = """
╔══════════════════════════════════════════════════╗
║       🤖  TASK AUTOMATION WITH PYTHON           ║
╠══════════════════════════════════════════════════╣
║  [1]  Move .jpg files to a new folder           ║
║  [2]  Extract emails from a .txt file           ║
║  [3]  Scrape webpage title & save               ║
║  [4]  Exit                                      ║
╚══════════════════════════════════════════════════╝
"""

TASK_MAP = {
    "1": task_move_jpg_files,
    "2": task_extract_emails,
    "3": task_scrape_title,
}


def main() -> None:
    while True:
        print(MENU)
        choice = input("  Select a task (1-4): ").strip()

        if choice in TASK_MAP:
            TASK_MAP[choice]()
            input("  Press Enter to return to the menu...")
        elif choice == "4":
            print("\n  Goodbye! 👋\n")
            break
        else:
            print("  ⚠  Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()