# Quick Start Guide

Get the Priority Pathfinder running in 2 minutes!

## Step 1: Open in VS Code

```bash
cd static-site
code .
```

## Step 2: Install Live Server Extension

1. Click Extensions icon (or press `Ctrl+Shift+X`)
2. Search for "Live Server"
3. Click Install on "Live Server" by Ritwick Dey

## Step 3: Launch the Site

1. Right-click `index.html` in VS Code
2. Select "Open with Live Server"
3. Your browser opens automatically at `http://localhost:5500/`

That's it! The site is now running.

## Step 4: Test the Game

1. Click "Explore CY26 H1 Priorities"
2. Select a Product (e.g., "ONEDRIVE")
3. Select an Endpoint (e.g., "OD WEB")
4. Select a Content Type (e.g., "FILES")
5. Select an Audience (e.g., "COMMERCIAL")
6. See the current → target maturity reveal!

## What You Should See

### Mission Section
- Mission statement with bold text
- Always visible at top

### Maturity Scale
- 4 levels: 🚫 Absent → 🌱 Foundational → 👍 Effective → 🌟 Best-in-Class
- Color-coded progression
- Descriptions for each level

### Game Interface
- Progressive reveal (one step at a time)
- Option buttons that animate on hover
- Completed steps show ✎ Click to change on hover
- Automatic reveal when path is complete

### Final Reveal
- Shows current and target maturity levels
- Large icons with bloom effect on target
- Scenario label displayed
- Cannot backtrack after reveal

## Troubleshooting

### Site won't load?
- Make sure Live Server is running (check status bar: "Port: 5500")
- Try hard refresh: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)

### Console errors?
- Press `F12` to open Developer Tools
- Check Console tab for specific errors
- Verify all files exist: index.html, styles.css, game.js, engine.js, data.json

### Styles look broken?
- Hard refresh to clear cache
- Check that styles.css is in same folder as index.html

### JavaScript errors?
- Verify you're using a modern browser (Chrome 90+, Firefox 88+, etc.)
- Make sure site is served via HTTP, not opened as file://

## Next Steps

### Share with Team
See `DEPLOYMENT.md` for options:
- Azure Static Web Apps (recommended for Microsoft)
- Netlify (drag & drop)
- GitHub Pages (git-based)

### Update Data
See `README.md` for maintenance workflow:
1. Edit `copilot-priorities.md`
2. Run `python build_spec.py`
3. Copy `spec.json` to `data.json`
4. Refresh browser

## Keyboard Shortcuts

- `F12` - Open Developer Tools (for debugging)
- `Ctrl+Shift+R` - Hard refresh (clear cache)
- `Ctrl+Shift+I` - Open DevTools Console

## Browser Recommendations

- **Chrome** - Best performance and DevTools
- **Firefox** - Good alternative with great DevTools
- **Edge** - Works well, built on Chromium
- **Safari** - Works but may have slight visual differences

## Common Questions

**Q: Can I share the localhost URL?**
A: Only if teammates are on same network. For persistent sharing, deploy to Azure/Netlify/GitHub Pages.

**Q: Do I need to restart Live Server after changes?**
A: No! Live Server auto-reloads on file changes. Just save and watch browser refresh.

**Q: Can I customize the styling?**
A: Yes! Edit `styles.css`. Colors, fonts, spacing all customizable.

**Q: How do I add new priorities?**
A: Edit the markdown file, rebuild spec.json, copy to data.json. See README.md for details.

**Q: Is there a mobile version?**
A: Yes! The site is fully responsive. Resize browser to test or open on mobile device.

## Quick Validation

Run this in terminal to validate everything works:

```bash
cd static-site
node test-validation.js
```

Should see:
- ✓ 33 scenarios loaded
- ✓ All tests passed

## Getting Help

1. Check browser console (`F12` → Console tab)
2. Review `DEPLOYMENT.md` for deployment issues
3. Review `README.md` for general questions
4. Check `IMPLEMENTATION-SUMMARY.md` for architecture details

Enjoy exploring the priorities! 🚀
