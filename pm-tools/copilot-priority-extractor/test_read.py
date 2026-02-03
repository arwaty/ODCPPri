import os

MARKDOWN_FILE = r"C:\Users\arwaty\OneDrive - Microsoft\Documents\Claude Code\Projects\OneDrive Copilot Priotities 2026\copilot-priorities.md"

print(f"Current directory: {os.getcwd()}")
print(f"File exists: {os.path.exists(MARKDOWN_FILE)}")
print(f"File path: {MARKDOWN_FILE}")
print("\nAttempting to read file...")

try:
    with open(MARKDOWN_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"✓ Successfully read {len(content)} characters")
    print("\nFirst 200 characters:")
    print(content[:200])
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print("\n\nNow testing markdown conversion...")
try:
    import markdown
    with open(MARKDOWN_FILE, 'r', encoding='utf-8') as f:
        md_content = f.read()
    html = markdown.markdown(md_content, extensions=['fenced_code', 'tables'])
    print(f"✓ Successfully converted to HTML ({len(html)} characters)")
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
