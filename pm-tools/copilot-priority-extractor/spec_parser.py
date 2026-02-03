"""
Parse copilot-priorities.md into a structured spec.
"""
import re


def load_spec(md_path: str) -> dict:
    """
    Parse the markdown file and return a structured spec dictionary.

    Returns:
        {
            "mission": str,
            "goals": str,
            "maturity_scale": {
                "not present": [description lines],
                "basic": [description lines],
                ...
            },
            "priorities": [
                {
                    "label": str,
                    "current": str,
                    "future": str,
                    "category_path": [str],
                    "notes": str or None
                },
                ...
            ]
        }
    """
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    spec = {
        "mission": "",
        "goals": "",
        "maturity_scale": {},
        "priorities": []
    }

    # Track current section and heading hierarchy
    current_section = None
    heading_stack = []  # [(level, text), ...]
    current_maturity_level = None
    maturity_buffer = []

    # Section accumulators
    mission_lines = []
    goals_lines = []

    in_priorities = False

    for line in lines:
        stripped = line.strip()

        # Detect headings
        if stripped.startswith('#'):
            # Parse heading
            level = 0
            while stripped[level] == '#':
                level += 1
            heading_text = stripped[level:].strip()

            # Update heading stack
            heading_stack = [h for h in heading_stack if h[0] < level]
            heading_stack.append((level, heading_text))

            # Check for major sections
            if level == 2 and "Mission" in heading_text:
                current_section = "mission"
                mission_lines = []
            elif level == 2 and "Goals" in heading_text:
                current_section = "goals"
                goals_lines = []
            elif level == 2 and "Capability Maturity Scale" in heading_text:
                current_section = "maturity_scale"
                current_maturity_level = None
            elif level == 1 and "AI Impact Priorities" in heading_text:
                current_section = "priorities"
                in_priorities = True

            # In maturity scale section, h3 is a level name
            if current_section == "maturity_scale" and level == 3:
                # Save previous level if exists
                if current_maturity_level:
                    spec["maturity_scale"][current_maturity_level] = maturity_buffer

                current_maturity_level = heading_text.lower()
                maturity_buffer = []

            continue

        # Skip horizontal rules and empty lines in structure tracking
        if stripped in ('', '---'):
            continue

        # Accumulate content based on current section
        if current_section == "mission" and stripped:
            mission_lines.append(line.rstrip())
        elif current_section == "goals" and stripped:
            goals_lines.append(line.rstrip())
        elif current_section == "maturity_scale" and current_maturity_level and stripped:
            maturity_buffer.append(stripped)
        elif in_priorities and stripped.startswith('- **'):
            # Parse priority entry
            priority = _parse_priority_line(stripped, heading_stack)
            if priority:
                spec["priorities"].append(priority)

    # Save last maturity level
    if current_maturity_level:
        spec["maturity_scale"][current_maturity_level] = maturity_buffer

    # Join accumulated sections
    spec["mission"] = '\n'.join(mission_lines)
    spec["goals"] = '\n'.join(goals_lines)

    return spec


def _parse_priority_line(line: str, heading_stack: list) -> dict:
    """
    Parse a priority line like:
    - **Files on OD Web - Commercial:** basic ➡️ great

    Returns dict with label, current, future, category_path, notes.
    """
    # Match pattern: - **<label>:** <current> ➡️ <future>
    match = re.match(r'^- \*\*(.+?):\*\*\s+(.+?)\s+➡️\s+(.+?)$', line)
    if not match:
        return None

    label = match.group(1).strip()
    current = match.group(2).strip()
    future = match.group(3).strip()

    # Extract notes (parenthetical content)
    notes = None
    paren_match = re.search(r'\(([^)]+)\)', label)
    if paren_match:
        notes = paren_match.group(1)

    # Build category path from heading stack (only h1 and h2 for priorities section)
    category_path = []
    for level, text in heading_stack:
        if level <= 3:  # Include h1, h2, h3
            # Clean emojis and extra whitespace
            clean_text = re.sub(r'[🚀🎯📁🌄]', '', text).strip()
            category_path.append(clean_text)

    return {
        "label": label,
        "current": current,
        "future": future,
        "category_path": category_path,
        "notes": notes
    }
