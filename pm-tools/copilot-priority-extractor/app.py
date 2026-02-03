import os
from flask import Flask, Response, jsonify, request, render_template_string
import markdown
import spec_parser
import engine

app = Flask(__name__)

# Use relative path for deployment compatibility
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MARKDOWN_FILE = os.path.join(BASE_DIR, "copilot-priorities.md")

# Load and cache spec and scenarios on startup
_spec = None
_scenarios = None


def get_spec():
    """Load spec (cached)."""
    global _spec
    if _spec is None:
        _spec = spec_parser.load_spec(MARKDOWN_FILE)
    return _spec


def get_scenarios():
    """Build scenarios (cached)."""
    global _scenarios
    if _scenarios is None:
        spec = get_spec()
        _scenarios = engine.build_scenarios(spec)
    return _scenarios

@app.route('/')
def index():
    try:
        # Read the file
        with open(MARKDOWN_FILE, 'r', encoding='utf-8') as f:
            md_content = f.read()

        # Convert to HTML
        html_content = markdown.markdown(md_content, extensions=['fenced_code', 'tables'])

        # Build response
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Copilot Priorities</title>
    <style>
        body {{
            max-width: 900px;
            margin: 40px auto;
            padding: 0 20px;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #333;
        }}
        h1, h2, h3 {{ margin-top: 1.5em; }}
        code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
        }}
        pre {{
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 1em 0;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }}
        th {{
            background: #f4f4f4;
        }}
        a {{
            color: #0078d4;
            text-decoration: none;
            font-weight: 500;
            transition: all 0.2s;
        }}
        a:hover {{
            color: #667eea;
        }}
        .nav {{
            margin-bottom: 16px;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.3);
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="nav">
        <a href="/">Rendered</a> | <a href="/raw">Raw Markdown</a> | <a href="/play">🎯 Play Priority Pathfinder</a>
    </div>
    {html_content}
</body>
</html>"""
        return html

    except Exception as e:
        import traceback
        error_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Error</title>
    <style>
        body {{
            max-width: 900px;
            margin: 40px auto;
            padding: 0 20px;
            font-family: monospace;
            color: #d73a49;
        }}
        pre {{
            background: #f6f8fa;
            padding: 16px;
            overflow-x: auto;
            border: 1px solid #d1d5da;
            border-radius: 6px;
        }}
    </style>
</head>
<body>
    <h1>Error</h1>
    <p><strong>Type:</strong> {type(e).__name__}</p>
    <p><strong>Message:</strong> {str(e)}</p>
    <h2>Full Traceback:</h2>
    <pre>{traceback.format_exc()}</pre>
    <h2>Debug Info:</h2>
    <p>File path: {MARKDOWN_FILE}</p>
    <p>File exists: {os.path.exists(MARKDOWN_FILE)}</p>
    <p>Working directory: {os.getcwd()}</p>
</body>
</html>"""
        return error_html, 500

@app.route('/raw')
def raw():
    try:
        with open(MARKDOWN_FILE, 'r', encoding='utf-8') as f:
            md_content = f.read()
        return Response(md_content, mimetype='text/plain')
    except Exception as e:
        return Response(
            f"Error: {type(e).__name__}: {str(e)}\nFile: {MARKDOWN_FILE}\nCWD: {os.getcwd()}",
            mimetype='text/plain',
            status=500
        )


# API Routes for Priority Pathfinder

@app.route('/api/spec')
def api_spec():
    """Return parsed spec summary (mission/goals/scale + counts)."""
    try:
        spec = get_spec()
        scenarios = get_scenarios()

        return jsonify({
            "mission": spec["mission"],
            "goals": spec["goals"],
            "maturity_scale": spec["maturity_scale"],
            "priority_count": len(spec["priorities"]),
            "scenario_count": len(scenarios)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/next', methods=['POST'])
def api_next():
    """
    Progressive reveal: given current selections, return next dimension and valid options.

    Request body: { "selections": {...} }
    Response: { "selections": {...}, "next_dimension": str, "options": [str], "done_possible": bool }
    """
    try:
        data = request.get_json() or {}
        selections = data.get("selections", {})

        scenarios = get_scenarios()
        result = engine.valid_next_options(scenarios, selections)

        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/reveal', methods=['POST'])
def api_reveal():
    """
    Reveal the answer: check if guess matches the actual priority for given selections.

    Request body: { "selections": {...}, "guess": str }
    Response: {
        "correct": bool,
        "guess": str,
        "actual_priority": str,
        "current_priority": str,
        "scenario_label": str,
        "category_path": [str]
    }
    """
    try:
        data = request.get_json() or {}
        selections = data.get("selections", {})
        guess = data.get("guess")

        if not guess:
            return jsonify({"error": "Missing 'guess' parameter"}), 400

        scenarios = get_scenarios()
        result = engine.resolve_scenario(scenarios, selections)

        if not result["found"]:
            return jsonify({"error": result["error"]}), 400

        response = {
            "correct": result["actual_priority"] == guess,
            "guess": guess,
            "actual_priority": result["actual_priority"],
            "current_priority": result["current"],
            "scenario_label": result["label"],
            "category_path": result["category_path"]
        }

        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/play')
def play():
    """Priority Pathfinder UI - interactive guessing game."""
    try:
        spec = get_spec()

        # Convert markdown sections to HTML for display
        mission_html = markdown.markdown(spec["mission"])
        goals_html = markdown.markdown(spec["goals"]) if spec["goals"].strip() else ""

        # Build maturity scale HTML with horizontal progression bar
        level_icons = {
            "absent": "🚫",
            "foundational": "🌱",
            "effective": "👍",
            "best-in-class": "🌟"
        }

        level_colors = {
            "absent": "#ffd4d4",
            "foundational": "#ffa726",
            "effective": "#0078d4",
            "best-in-class": "#22c55e"
        }

        # Build progression bar HTML
        scale_html = '<div class="progression-container">'
        scale_html += '<h2 class="maturity-scale-header">Capability Maturity Scale</h2>'
        scale_html += '<div class="progression-items-wrapper">'
        levels = list(spec["maturity_scale"].items())

        for idx, (level, descriptions) in enumerate(levels):
            icon = level_icons.get(level, "•")
            color = level_colors.get(level, "#999")

            # Format descriptions properly
            desc_html = ""
            for desc in descriptions:
                clean_desc = desc.strip()
                if clean_desc:
                    # Check if it's an example line
                    if clean_desc.startswith("**Example"):
                        # Remove ** and make italic
                        clean_desc = clean_desc.replace("**", "")
                        desc_html += f"<p><em>{clean_desc}</em></p>"
                    else:
                        desc_html += f"<p>{clean_desc}</p>"

            # Add connector line (except for last item)
            connector = '' if idx == len(levels) - 1 else '<div class="progression-line"></div>'

            scale_html += f'''
            <div class="progression-item">
                <div class="progression-node" style="background: {color};">
                    <span class="progression-icon">{icon}</span>
                </div>
                <div class="progression-label">{level.title()}</div>
                <div class="progression-description">{desc_html}</div>
            </div>
            {connector}
            '''

        scale_html += '</div>'  # Close progression-items-wrapper
        scale_html += '</div>'  # Close progression-container

        return render_template_string(PLAY_TEMPLATE,
                                     mission=mission_html,
                                     goals=goals_html,
                                     show_goals=bool(spec["goals"].strip()),
                                     maturity_scale=scale_html)
    except Exception as e:
        return f"Error loading game: {e}", 500


# HTML template for /play
PLAY_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>OneDrive x Copilot Priority Pathfinder</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", sans-serif;
            line-height: 1.5;
            color: #1a1a1a;
            max-width: 1100px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #0078d4 50%, #764ba2 100%);
            background-attachment: fixed;
            min-height: 100vh;
        }
        .container {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            padding: 30px 40px;
            border-radius: 24px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.3);
        }
        h1 {
            margin-top: 0;
            margin-bottom: 0.5em;
            background: linear-gradient(135deg, #0078d4 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 36px;
            font-weight: 600;
            letter-spacing: -0.5px;
        }
        h2 {
            color: #2d3748;
            margin-top: 1em;
            margin-bottom: 0.5em;
            font-weight: 600;
            font-size: 22px;
            letter-spacing: -0.3px;
        }
        h3 { color: #4a5568; font-weight: 600; }
        h4 { color: #718096; margin-bottom: 0.5em; font-weight: 600; }

        /* Always visible section */
        #always-visible {
            margin-bottom: 1.2em;
            padding-bottom: 1.2em;
            border-bottom: 2px solid rgba(255, 255, 255, 0.3);
        }

        /* Intro section */
        #intro { }
        .mission-section {
            margin-bottom: 1.2em;
            line-height: 1.6;
            font-size: 1.05em;
            padding: 18px 20px;
            background: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(10px);
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.4);
        }
        .mission-section p { margin: 0; font-size: 1em; font-weight: 400; }
        .mission-section strong { font-weight: 600; color: #2d3748; }
        .instructions-section {
            margin: 1.2em 0;
            padding: 20px 25px;
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.4);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
            text-align: left;
        }
        .instructions-section p {
            color: #2d3748;
            line-height: 1.6;
            margin: 0 0 16px 0;
            font-size: 1.05em;
            font-weight: 400;
        }
        .instructions-section .big-button {
            margin: 0 auto;
            width: auto;
            display: block;
        }
        .maturity-scale {
            margin: 1.2em 0 0 0;
        }
        .maturity-scale-header {
            font-size: 20px;
            font-weight: 600;
            color: #2d3748;
            margin: 0 0 25px 0;
            letter-spacing: -0.3px;
            text-align: center;
        }

        /* Horizontal Progression Bar */
        .progression-container {
            padding: 30px 20px 25px 20px;
            background: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border-radius: 20px;
            margin: 0;
            border: 1px solid rgba(255, 255, 255, 0.4);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
        }

        .progression-items-wrapper {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
        }

        .progression-item {
            display: flex;
            flex-direction: column;
            align-items: center;
            flex: 1;
            max-width: 180px;
        }

        .progression-node {
            width: 64px;
            height: 64px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            position: relative;
            border: 2px solid rgba(255, 255, 255, 0.5);
        }

        .progression-node:hover {
            transform: scale(1.08) translateY(-2px);
            box-shadow: 0 8px 18px rgba(0, 0, 0, 0.2);
        }

        .progression-icon {
            font-size: 30px;
        }

        .progression-label {
            margin-top: 10px;
            font-weight: 600;
            font-size: 15px;
            color: #2d3748;
            text-align: center;
            text-transform: capitalize;
            letter-spacing: -0.2px;
        }

        .progression-description {
            margin-top: 6px;
            font-size: 12.5px;
            color: #4a5568;
            text-align: center;
            line-height: 1.55;
            padding: 0 5px;
        }

        .progression-description p {
            margin: 4px 0;
        }

        .progression-description p:first-child {
            margin-top: 0;
        }

        .progression-description p:last-child {
            margin-bottom: 0;
        }

        .progression-description em {
            color: #718096;
            font-style: italic;
        }

        .progression-line {
            flex: 0 0 35px;
            height: 3px;
            background: linear-gradient(90deg, rgba(200, 200, 200, 0.5) 0%, rgba(150, 150, 150, 0.5) 100%);
            margin: 32px 5px 0 5px;
            align-self: flex-start;
            border-radius: 2px;
        }

        @media (max-width: 768px) {
            .progression-container {
                flex-direction: column;
                align-items: center;
            }
            .progression-line {
                display: none;
            }
            .progression-item {
                margin: 15px 0;
                max-width: 100%;
            }
        }

        /* Buttons */
        button {
            background: linear-gradient(135deg, #0078d4 0%, #667eea 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            font-size: 15px;
            font-weight: 500;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 12px rgba(0, 120, 212, 0.3);
        }
        button:hover:not(:disabled) {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(0, 120, 212, 0.4);
        }
        button:disabled {
            background: rgba(200, 200, 200, 0.5);
            cursor: not-allowed;
            opacity: 0.6;
            box-shadow: none;
        }

        .big-button {
            font-size: 17px;
            padding: 14px 32px;
            display: block;
            width: 100%;
            max-width: 400px;
            margin: 0;
            font-weight: 600;
            letter-spacing: 0.3px;
        }

        /* Game section */
        #game { display: none; }

        /* Steps */
        .step {
            margin: 20px 0;
            padding: 20px;
            border-radius: 16px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
        }

        /* Entrance animations */
        .step.step-enter {
            animation: slideInUp 0.5s cubic-bezier(0.25, 0.1, 0.25, 1) forwards;
        }

        @keyframes slideInUp {
            from {
                opacity: 0;
                transform: translateY(8px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .options.options-enter {
            animation: fadeIn 0.4s ease-out forwards;
        }

        @keyframes fadeIn {
            from {
                opacity: 0;
            }
            to {
                opacity: 1;
            }
        }
        .step.pending {
            background: rgba(240, 240, 240, 0.4);
            backdrop-filter: blur(5px);
            opacity: 0.5;
        }
        .step.active {
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(12px);
            border: 2px solid #0078d4;
            box-shadow: 0 4px 16px rgba(0, 120, 212, 0.2);
        }
        .step.completed {
            background: rgba(245, 245, 245, 0.6);
            backdrop-filter: blur(8px);
            opacity: 0.85;
            cursor: pointer;
            border: 1px solid rgba(0, 120, 212, 0.2);
        }
        .step.completed::after {
            content: '✎ Click to change';
            position: absolute;
            top: 12px;
            right: 20px;
            font-size: 12px;
            color: #999;
            opacity: 0;
            transition: opacity 0.2s;
        }
        .step.completed:hover {
            opacity: 1;
            border: 2px solid #0078d4;
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 120, 212, 0.25);
            background: rgba(255, 255, 255, 0.75);
        }
        .step.completed:hover::after {
            opacity: 1;
        }
        /* Hide click to change after reveal */
        .step.completed.locked {
            cursor: default;
        }
        .step.completed.locked::after {
            display: none;
        }
        .step.completed.locked:hover {
            opacity: 0.85;
            border: 1px solid rgba(0, 120, 212, 0.2);
            transform: none;
            box-shadow: none;
            background: rgba(245, 245, 245, 0.6);
        }

        .step-label {
            font-weight: 600;
            font-size: 18px;
            color: #4a5568;
            margin-bottom: 12px;
            text-transform: capitalize;
            letter-spacing: -0.2px;
        }
        .step.active .step-label {
            color: #0078d4;
            font-weight: 600;
        }

        .options {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
        }
        .option-btn {
            flex: 0 1 auto;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 500;
            background: rgba(255, 255, 255, 0.7);
            color: #555;
            border: 1px solid rgba(0, 0, 0, 0.1);
            border-radius: 20px;
            transition: all 0.2s ease;
            white-space: nowrap;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            animation: fadeInScale 0.4s cubic-bezier(0.25, 0.1, 0.25, 1) backwards;
        }

        @keyframes fadeInScale {
            from {
                opacity: 0;
                transform: scale(0.97);
            }
            to {
                opacity: 1;
                transform: scale(1);
            }
        }
        .option-btn:hover:not(:disabled):not(.selected) {
            background: rgba(255, 255, 255, 0.9);
            border-color: rgba(0, 120, 212, 0.3);
            color: #0078d4;
            transform: scale(1.05);
            box-shadow: 0 3px 8px rgba(0, 120, 212, 0.2);
        }
        .option-btn.selected {
            background: linear-gradient(135deg, #0078d4 0%, #667eea 100%);
            border-color: transparent;
            color: white;
            box-shadow: 0 3px 10px rgba(0, 120, 212, 0.3);
        }
        .option-btn:disabled {
            opacity: 0.5;
        }

        /* Priority Reveal - Center Stage */
        .reveal-card {
            animation: revealFadeIn 0.6s cubic-bezier(0.4, 0, 0.2, 1);
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
            margin: 30px 0 !important;
            backdrop-filter: none !important;
            box-shadow: none !important;
        }

        @keyframes revealFadeIn {
            from {
                opacity: 0;
                transform: translateY(30px) scale(0.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }

        .reveal-container {
            background: linear-gradient(135deg, rgba(230, 240, 255, 0.6) 0%, rgba(240, 230, 255, 0.5) 100%);
            backdrop-filter: blur(16px);
            border-radius: 28px;
            padding: 50px 60px;
            border: none;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
            text-align: center;
        }

        .reveal-scenario-label {
            font-size: 24px;
            font-weight: 600;
            background: linear-gradient(135deg, #0078d4 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 40px;
            letter-spacing: -0.3px;
        }

        .reveal-journey {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 60px;
            margin: 20px 0;
            padding: 0 20px;
        }

        .reveal-current,
        .reveal-target {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 12px;
            transition: transform 0.3s ease, opacity 0.3s ease;
            cursor: pointer;
        }

        .reveal-current {
            opacity: 0.7;
        }

        .reveal-current:hover {
            opacity: 0.9;
            transform: scale(1.05);
        }

        .reveal-target {
            position: relative;
        }

        .reveal-target:hover {
            transform: scale(1.08);
        }

        /* Soft bloom effect */
        .reveal-target::before {
            content: '';
            position: absolute;
            inset: -30px;
            background: radial-gradient(circle, var(--target-color) 0%, transparent 70%);
            border-radius: 50%;
            opacity: 0;
            animation: bloom 3s ease-in-out infinite;
            filter: blur(20px);
        }

        @keyframes bloom {
            0%, 100% { transform: scale(0.8); opacity: 0.2; }
            50% { transform: scale(1.1); opacity: 0.4; }
        }

        /* Shimmer particles */
        .reveal-target::after {
            content: '';
            position: absolute;
            inset: -40px;
            background:
                radial-gradient(circle at 50% 0%, var(--target-color) 0%, transparent 3%),
                radial-gradient(circle at 100% 50%, var(--target-color) 0%, transparent 3%),
                radial-gradient(circle at 50% 100%, var(--target-color) 0%, transparent 3%),
                radial-gradient(circle at 0% 50%, var(--target-color) 0%, transparent 3%);
            animation: shimmer 4s linear infinite;
            opacity: 0.6;
        }

        @keyframes shimmer {
            0% { transform: rotate(0deg); opacity: 0.4; }
            50% { opacity: 0.8; }
            100% { transform: rotate(360deg); opacity: 0.4; }
        }

        .reveal-icon {
            font-size: 64px;
            filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.1));
        }

        .reveal-icon-large {
            font-size: 96px;
            animation: iconPop 0.5s ease-out 0.3s both;
        }

        @keyframes iconPop {
            0% { transform: scale(0); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }

        .reveal-maturity-label {
            font-size: 20px;
            font-weight: 600;
            color: #2d3748;
            text-transform: capitalize;
        }

        .reveal-target-text {
            font-size: 26px;
            background: linear-gradient(135deg, #0078d4 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .reveal-arrow {
            font-size: 48px;
            color: #999;
            animation: arrowSlide 0.5s ease-out 0.2s both;
        }

        @keyframes arrowSlide {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
        }

        .reveal-badge {
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            padding: 4px 12px;
            border-radius: 12px;
            background: #e0e0e0;
            color: #666;
            letter-spacing: 0.5px;
        }

        .reveal-badge-target {
            color: white;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        /* History */
        .history {
            margin-top: 30px;
            padding: 20px;
            background: rgba(245, 245, 245, 0.6);
            backdrop-filter: blur(10px);
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.4);
        }
        .history h3 {
            margin-top: 0;
            color: #2d3748;
            font-weight: 600;
        }
        .history-item {
            padding: 14px;
            margin: 10px 0;
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(8px);
            border-radius: 12px;
            font-size: 14px;
            border-left: 4px solid #0078d4;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        }

        /* Controls */
        .controls {
            margin-top: 24px;
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            justify-content: center;
            align-items: center;
        }
        .controls button {
            font-size: 15px;
            padding: 12px 24px;
        }
        .primary-btn {
            background: linear-gradient(135deg, #0078d4 0%, #667eea 100%);
            color: white;
        }
        .secondary-btn {
            background: rgba(255, 255, 255, 0.7);
            color: #666;
            border: 1px solid #ccc;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
        }
        .secondary-btn:hover:not(:disabled) {
            background: rgba(255, 255, 255, 0.9);
            color: #333;
            transform: translateY(-1px);
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.15);
        }

        /* Loading spinner */
        .spinner {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 3px solid #f3f3f3;
            border-top: 3px solid #0078d4;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        @media (max-width: 600px) {
            body { padding: 10px; }
            .container { padding: 15px; }
            .option-btn, .guess-btn { min-width: 100%; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>✨ OneDrive x Copilot Priority Pathfinder</h1>

        <!-- Always Visible Section -->
        <div id="always-visible">
            <div class="mission-section">
                {{ mission|safe }}
            </div>

            {% if show_goals %}
            <h2>Goals</h2>
            {{ goals|safe }}
            {% endif %}

            <div class="maturity-scale">
                {{ maturity_scale|safe }}
            </div>
        </div>

        <!-- Intro Section (hide after game starts) -->
        <div id="intro">
            <div class="instructions-section">
                <p>Explore our OneDrive × Copilot priorities for CY26 H1 by selecting a path through our opportunities. Each choice reveals where we are today and where we're heading on our capability maturity journey.</p>
                <button class="big-button" onclick="startGame()">Explore CY26 H1 Priorities</button>
            </div>
        </div>

        <!-- Game Section -->
        <div id="game">
            <div id="steps"></div>

            <div class="controls">
                <button class="secondary-btn" onclick="clearHistory()">Clear history</button>
                <button class="primary-btn" onclick="resetScenario()">Explore another priority</button>
            </div>

            <div class="history" id="history-section" style="display:none;">
                <h3>Recent Explorations</h3>
                <div id="history-list"></div>
            </div>
        </div>
    </div>

    <script>
        // State
        let selections = {};
        let dimensions = [];
        let history = [];
        let isRevealed = false;

        function startGame() {
            // Hide only the intro instructions, keep mission and maturity scale visible
            document.getElementById('intro').style.display = 'none';
            document.getElementById('game').style.display = 'block';
            resetScenario();
        }

        async function resetScenario() {
            selections = {};
            dimensions = [];
            isRevealed = false;
            document.getElementById('steps').innerHTML = '';
            await loadNextStep();
        }

        function clearHistory() {
            history = [];
            updateHistory();
        }

        async function loadNextStep() {
            try {
                const response = await fetch('/api/next', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ selections })
                });
                const data = await response.json();

                if (data.error) {
                    alert('Error: ' + data.error);
                    return;
                }

                if (data.done_possible) {
                    // Automatically reveal when selections are complete
                    await autoReveal();
                } else {
                    // Show next dimension selection
                    showDimensionStep(data.next_dimension, data.options);
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Failed to load next step');
            }
        }

        function showDimensionStep(dimension, options) {
            // Track this dimension
            if (!dimensions.includes(dimension)) {
                dimensions.push(dimension);
            }

            // Render all steps
            renderSteps();
        }

        function renderSteps() {
            const stepsDiv = document.getElementById('steps');
            stepsDiv.innerHTML = '';

            dimensions.forEach((dim, index) => {
                const step = document.createElement('div');
                step.className = 'step';

                // Regular dimension step
                const isCompleted = selections.hasOwnProperty(dim);
                const isActive = !isCompleted && index === Object.keys(selections).length;

                if (isCompleted) {
                    step.className = isRevealed ? 'step completed locked' : 'step completed';
                    if (!isRevealed) {
                        step.onclick = () => backtrack(dim);
                    }
                } else if (isActive) {
                    step.className = 'step active step-enter';
                } else {
                    step.className = 'step pending';
                }

                const label = formatDimensionLabel(dim);
                step.innerHTML = `<div class="step-label">${label}</div>`;

                if (isCompleted) {
                    step.innerHTML += `<div class="options">
                        <button class="option-btn selected" disabled>${formatOptionLabel(selections[dim])}</button>
                    </div>`;
                } else if (isActive) {
                    step.innerHTML += `<div class="options options-enter" id="options-${dim}"></div>`;
                    setTimeout(() => loadOptionsForDimension(dim), 0);
                } else {
                    step.innerHTML += `<div style="color:#999;">Waiting...</div>`;
                }

                stepsDiv.appendChild(step);
            });

            // Add reveal result if revealed
            if (isRevealed && window.revealData) {
                const maturityIcons = {
                    'absent': '🚫',
                    'foundational': '🌱',
                    'effective': '👍',
                    'best-in-class': '🌟'
                };
                const maturityColors = {
                    'absent': '#ffd4d4',
                    'foundational': '#ffa726',
                    'effective': '#0078d4',
                    'best-in-class': '#22c55e'
                };

                const currentIcon = maturityIcons[window.revealData.current_priority] || '•';
                const targetIcon = maturityIcons[window.revealData.actual_priority] || '•';
                const targetColor = maturityColors[window.revealData.actual_priority] || '#22c55e';

                const resultStep = document.createElement('div');
                resultStep.className = 'step active reveal-card';
                resultStep.innerHTML = `
                    <div class="reveal-container" style="border-color: ${targetColor};">
                        <div class="reveal-scenario-label">${window.revealData.scenario_label}</div>
                        <div class="reveal-journey">
                            <div class="reveal-current">
                                <div class="reveal-icon">${currentIcon}</div>
                                <div class="reveal-maturity-label">${capitalizeFirst(window.revealData.current_priority)}</div>
                                <div class="reveal-badge">Current</div>
                            </div>
                            <div class="reveal-arrow">➜</div>
                            <div class="reveal-target" style="--target-color: ${targetColor};">
                                <div class="reveal-icon reveal-icon-large">${targetIcon}</div>
                                <div class="reveal-maturity-label reveal-target-text">${capitalizeFirst(window.revealData.actual_priority)}</div>
                                <div class="reveal-badge reveal-badge-target" style="background: ${targetColor};">CY26 H1 Target</div>
                            </div>
                        </div>
                    </div>
                `;
                stepsDiv.appendChild(resultStep);
            }

            // Smooth scroll to the newest content
            setTimeout(() => {
                const lastStep = stepsDiv.lastElementChild;
                if (lastStep) {
                    lastStep.scrollIntoView({
                        behavior: 'smooth',
                        block: 'center'
                    });
                }
            }, 100);
        }

        function capitalizeFirst(str) {
            return str.replace(/-/g, ' ').split(' ').map(word =>
                word.charAt(0).toUpperCase() + word.slice(1)
            ).join(' ');
        }

        async function loadOptionsForDimension(dimension) {
            const response = await fetch('/api/next', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ selections })
            });
            const data = await response.json();

            if (data.next_dimension === dimension && data.options) {
                const optionsDiv = document.getElementById(`options-${dimension}`);
                if (optionsDiv) {
                    optionsDiv.innerHTML = data.options.map((opt, index) =>
                        `<button class="option-btn" style="animation-delay: ${index * 0.03}s" onclick="selectOption('${dimension}', '${opt}')">${formatOptionLabel(opt)}</button>`
                    ).join('');
                }
            }
        }

        function selectOption(dimension, value) {
            selections[dimension] = value;
            loadNextStep();
        }

        function backtrack(dimension) {
            if (isRevealed) return; // Can't backtrack after revealing

            // Remove this dimension and all after it
            const index = dimensions.indexOf(dimension);
            dimensions = dimensions.slice(0, index + 1);

            // Remove selections after this dimension
            const dimOrder = dimensions.slice(0, -1);
            const newSelections = {};
            dimOrder.forEach(dim => {
                if (selections[dim]) {
                    newSelections[dim] = selections[dim];
                }
            });
            selections = newSelections;

            // Reload
            renderSteps();
            loadNextStep();
        }

        async function autoReveal() {
            try {
                // Fetch the actual priority without guessing
                const response = await fetch('/api/reveal', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ selections, guess: 'not present' }) // dummy guess
                });
                const data = await response.json();

                if (data.error) {
                    alert('Error: ' + data.error);
                    return;
                }

                // Store reveal data and mark as revealed
                isRevealed = true;
                window.revealData = data;

                // Add to history
                history.unshift({
                    label: data.scenario_label,
                    actual: data.actual_priority,
                    current: data.current_priority,
                    selections: {...selections}
                });
                if (history.length > 10) history.pop();

                updateHistory();
                renderSteps();
            } catch (error) {
                console.error('Error:', error);
                alert('Failed to reveal priority');
            }
        }

        function updateHistory() {
            const historySection = document.getElementById('history-section');
            const historyList = document.getElementById('history-list');

            if (history.length === 0) {
                historySection.style.display = 'none';
                return;
            }

            historySection.style.display = 'block';
            historyList.innerHTML = history.map(item => `
                <div class="history-item correct">
                    <strong>${item.label}</strong><br>
                    Current: ${item.current} → Target: ${item.actual}
                </div>
            `).join('');
        }

        function formatDimensionLabel(dim) {
            const labels = {
                'surface': 'Product',
                'content_type': 'Content Type',
                'endpoint': 'Endpoint',
                'audience': 'Audience',
                'meta_outcome': 'Meta Outcome',
                'how_we_work': 'How We Work',
                'catalyst_type': 'Catalyst Type'
            };
            return labels[dim] || dim;
        }

        function formatOptionLabel(option) {
            // Convert to uppercase and replace underscores with spaces
            return option.replace(/_/g, ' ').toUpperCase();
        }
    </script>
</body>
</html>
"""


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True') == 'True'
    print(f"Open http://127.0.0.1:{port}/")
    app.run(host='0.0.0.0', port=port, debug=debug)
