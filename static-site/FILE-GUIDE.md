# File Guide

Quick reference for what each file does.

## Core Application Files (Required)

### index.html (2.0K)
```
Main HTML structure
├─ Container with title
├─ Mission section (loaded from data.json)
├─ Maturity scale (loaded from data.json)
├─ Intro with "Explore" button
└─ Game interface (steps, controls, history)
```
**When to modify:** Never (unless changing layout)

### styles.css (15K)
```
All styling
├─ Glassmorphic effects (blur, transparency)
├─ Responsive layout (mobile-friendly)
├─ Animations (slide, fade, bloom)
├─ Color scheme (purple/blue gradient)
└─ Maturity scale progression
```
**When to modify:** To change colors, fonts, spacing

### game.js (13K)
```
Game logic & UI
├─ Load data from data.json
├─ Render mission & maturity scale
├─ Handle user selections
├─ Update UI (steps, options, reveal)
├─ Manage history
└─ Scroll & animations
```
**When to modify:** To change game behavior or add features

### engine.js (6.0K)
```
Core filtering logic (ported from Python)
├─ filterScenarios() - Filter by selections
├─ getValidNextOptions() - Get next step
└─ resolveScenario() - Find final scenario
```
**When to modify:** To change filtering rules

### data.json (26K)
```
All scenario data
├─ spec
│   ├─ mission
│   ├─ goals
│   └─ maturity_scale
└─ scenarios (33 items)
    ├─ selections (surface, endpoint, etc.)
    ├─ actual_priority (target)
    ├─ current (current maturity)
    └─ label
```
**When to modify:** When priorities change (see update workflow)

## Documentation Files (Helpful)

### QUICKSTART.md (3.8K)
**Read this first!** Get running in 2 minutes.
- Install Live Server
- Launch site
- Test game flow

### README.md (2.6K)
General overview and quick reference.
- Running locally (3 methods)
- Browser compatibility
- Update workflow

### DEPLOYMENT.md (6.3K)
Detailed deployment guides.
- Azure Static Web Apps (step-by-step)
- Netlify (drag & drop)
- GitHub Pages (git-based)
- Verification checklist
- Troubleshooting

### IMPLEMENTATION-SUMMARY.md (7.2K)
Technical details of the conversion.
- What was built
- Key decisions
- Testing results
- Performance metrics

### FILE-GUIDE.md (this file)
You are here! Quick reference for all files.

## Testing Files (Optional)

### test-validation.js (4.5K)
Node.js validation script.
```bash
node test-validation.js
```
Tests:
- Data structure
- Scenario filtering
- Progressive selection
- All scenarios reachable

## File Dependencies

```
index.html
├── styles.css (stylesheet)
├── game.js (ES6 module)
│   ├── engine.js (ES6 module)
│   └── data.json (fetch API)
└── [onclick handlers from game.js]
```

## Data Flow

```
User Action → game.js → engine.js → data.json
                ↓
            Update UI
```

1. User clicks option
2. `game.js` updates selections
3. Calls `engine.js` functions
4. Filters `data.json` scenarios
5. Returns next options
6. `game.js` renders UI

## Modification Scenarios

### Change Colors
Edit `styles.css`:
- Line 7: Background gradient
- Line 17: Container background
- Line 52-57: Title gradient
- Line 536-541: Button gradient

### Change Mission Text
Edit `data.json`:
- Find `"mission": "..."`
- Update text (supports **bold** and *italic*)
- Refresh browser

### Add New Priority
1. Edit `copilot-priorities.md` in parent project
2. Run `python build_spec.py`
3. Copy `spec.json` to `data.json`
4. Refresh browser

### Change Maturity Levels
Edit `data.json`:
- Find `"maturity_scale": {...}`
- Update descriptions
- Icons defined in `game.js` (lines 230-241)

### Add Analytics
Add to `index.html` before `</head>`:
```html
<!-- Google Analytics -->
<script async src="..."></script>
```

## File Size Breakdown

```
Core application:   62K
├── data.json       26K (40%)
├── styles.css      15K (24%)
├── game.js         13K (21%)
├── engine.js        6K  (10%)
└── index.html       2K  (3%)

Documentation:      25K
├── DEPLOYMENT.md    6K
├── IMPL-SUMMARY.md  7K
├── QUICKSTART.md    4K
├── test-val.js      5K
├── README.md        3K
└── FILE-GUIDE.md    3K

Total:              87K
```

## Loading Order

1. Browser loads `index.html`
2. Parses HTML, finds `<link>` for styles.css
3. Loads and applies `styles.css`
4. Finds `<script type="module" src="game.js">`
5. Loads `game.js` as ES6 module
6. `game.js` imports from `engine.js`
7. `game.js` fetches `data.json`
8. Renders mission and maturity scale
9. Waits for user to click "Explore"

## Browser Console

Press `F12` to open Developer Tools:

**Console Tab** - See JavaScript logs:
- `Data loaded successfully:` - data.json loaded
- Any errors appear here in red

**Network Tab** - See HTTP requests:
- `data.json` should show 200 OK
- Check size and timing

**Elements Tab** - Inspect HTML:
- See rendered DOM
- Check applied styles

## Quick Edits

**Change background:**
```css
/* styles.css line 7 */
background: linear-gradient(135deg, #667eea 0%, #0078d4 50%, #764ba2 100%);
```

**Change title:**
```html
<!-- index.html line 13 -->
<h1>✨ OneDrive x Copilot Priority Pathfinder</h1>
```

**Change button text:**
```html
<!-- index.html line 29 -->
<button class="big-button" onclick="startGame()">Explore CY26 H1 Priorities</button>
```

## Version Control Recommendations

**.gitignore**
```
# Don't ignore anything - all files needed
```

**Commit frequently:**
```bash
git add .
git commit -m "Update priorities for Q2"
git push
```

## Backup Strategy

Before making changes:
```bash
cp data.json data.json.backup
cp styles.css styles.css.backup
```

To restore:
```bash
cp data.json.backup data.json
```

## Performance Tips

1. **Optimize data.json**
   - Already optimized at 26K
   - Gzip reduces to ~6K

2. **Cache static files**
   - Azure/Netlify/GitHub handle automatically
   - Set cache headers for 1 day

3. **Minimize CSS**
   - Current: 15K readable
   - Can minify to ~10K (not recommended)

4. **Preload critical resources**
   Add to `<head>`:
   ```html
   <link rel="preload" href="data.json" as="fetch">
   ```

## Security Notes

- No backend = No server vulnerabilities
- No user input = No XSS risk
- No database = No SQL injection
- Data is public (visible in data.json)
- Add auth if needed (Azure AD, Netlify Identity)

## Summary

**Must read:** QUICKSTART.md
**Must have:** Core 5 files (HTML, CSS, JS, JS, JSON)
**Nice to have:** Documentation files
**Optional:** test-validation.js

That's it! Simple, clean, maintainable.
