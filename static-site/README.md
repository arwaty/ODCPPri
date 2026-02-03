# OneDrive x Copilot Priority Pathfinder - Static Site

This is a standalone static HTML/CSS/JavaScript version of the Priority Pathfinder application. It can be easily shared and deployed without requiring Python or Flask.

## Files

- **index.html** - Main HTML structure and layout
- **styles.css** - All styling (extracted from Flask template)
- **game.js** - Game logic and UI interactions
- **engine.js** - Core filtering and scenario resolution logic (ported from Python)
- **data.json** - All scenario data (copy of spec.json with built scenarios)

## Running Locally

### Option 1: VS Code Live Server (Recommended)

1. Install the "Live Server" extension in VS Code
2. Right-click `index.html` → "Open with Live Server"
3. Browser opens at http://localhost:5500/

### Option 2: Python HTTP Server

```bash
cd static-site
python -m http.server 8000
```

Then open http://localhost:8000/ in your browser.

### Option 3: Node.js HTTP Server

```bash
cd static-site
npx http-server -p 8000
```

Then open http://localhost:8000/ in your browser.

## Deployment Options

### Azure Static Web Apps (Recommended for Microsoft employees)

1. Install "Azure Static Web Apps" extension in VS Code
2. Press `Ctrl+Shift+P` → "Azure Static Web Apps: Create Static Web App"
3. Follow prompts to deploy
4. Get shareable URL: `https://<app-name>.azurestaticapps.net/`

### Netlify

1. Drag the `static-site` folder to https://app.netlify.com/drop
2. Get shareable URL: `https://<random-name>.netlify.app/`
3. Customize domain in Netlify settings if needed

### GitHub Pages

1. Create new repo and push static-site contents
2. Enable GitHub Pages in Settings → Pages
3. Get URL: `https://<username>.github.io/<repo-name>/`

## Updating Data

When priorities need updating:

1. Edit `../pm-tools/copilot-priority-extractor/copilot-priorities.md`
2. Run `python build_spec.py` from the copilot-priority-extractor directory
3. Copy updated `spec.json` to `static-site/data.json`:
   ```bash
   cp pm-tools/copilot-priority-extractor/spec.json static-site/data.json
   ```
4. Test locally with Live Server
5. If deployed, commit and push changes (auto-deploys via CI/CD)

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

Requires ES6 module support and modern CSS features (CSS Grid, Flexbox, backdrop-filter).

## Technical Notes

- Uses ES6 modules (`type="module"` in script tag)
- Must be served via HTTP server (not `file://`) due to module imports and fetch API
- All logic is client-side - no backend required
- CORS-safe (all files served from same origin)
