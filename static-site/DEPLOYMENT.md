# Deployment Guide

This guide walks through deploying the Priority Pathfinder static site to various hosting platforms using VS Code.

## Prerequisites

- VS Code installed
- Static site files in the `static-site` directory
- Git (for some deployment methods)

## Method 1: Azure Static Web Apps (Recommended for Microsoft)

### Setup

1. **Install Extension**
   - Open VS Code
   - Go to Extensions (Ctrl+Shift+X)
   - Search for "Azure Static Web Apps"
   - Install the extension

2. **Deploy**
   - Press `Ctrl+Shift+P`
   - Type "Azure Static Web Apps: Create Static Web App..."
   - Select your Azure subscription
   - Enter app name (e.g., "onedrive-priority-pathfinder")
   - Select region (e.g., "East US 2")
   - Choose "Custom" for build preset
   - Set app location: `/static-site`
   - Leave build location empty (no build needed)
   - Leave API location empty (no API needed)

3. **Access Your Site**
   - After deployment completes, you'll get a URL like:
     `https://onedrive-priority-pathfinder.azurestaticapps.net/`
   - Share this URL with your team!

### Update Your Site

1. Make changes to files in `static-site`
2. Commit and push to your repo
3. GitHub Actions automatically redeploys
4. Changes appear in 1-2 minutes

### Custom Domain (Optional)

1. In Azure Portal, go to your Static Web App
2. Click "Custom domains"
3. Add your custom domain
4. Follow DNS configuration instructions

## Method 2: Netlify

### Setup

1. **Create Account**
   - Go to https://www.netlify.com/
   - Sign up (can use GitHub account)

2. **Deploy via Drag & Drop**
   - Go to https://app.netlify.com/drop
   - Drag the entire `static-site` folder onto the page
   - Wait for upload and deployment
   - Get URL like: `https://random-name-12345.netlify.app/`

3. **Or Deploy via CLI**
   ```bash
   npm install -g netlify-cli
   cd static-site
   netlify deploy
   # Follow prompts
   # Use netlify deploy --prod for production
   ```

### Update Your Site

- Drag & Drop: Drag folder again to update
- CLI: Run `netlify deploy --prod` again
- GitHub: Connect repo for auto-deploy on push

### Custom Domain

1. In Netlify dashboard, go to "Domain settings"
2. Click "Add custom domain"
3. Follow DNS configuration instructions

## Method 3: GitHub Pages

### Setup

1. **Create Repository**
   ```bash
   cd static-site
   git init
   git add .
   git commit -m "Initial commit"
   ```

2. **Push to GitHub**
   ```bash
   # Create repo on GitHub first, then:
   git remote add origin https://github.com/YOUR_USERNAME/priority-pathfinder.git
   git branch -M main
   git push -u origin main
   ```

3. **Enable GitHub Pages**
   - Go to repo Settings → Pages
   - Source: Deploy from a branch
   - Branch: `main` / `root`
   - Click Save

4. **Access Your Site**
   - URL: `https://YOUR_USERNAME.github.io/priority-pathfinder/`
   - Takes 1-2 minutes to deploy

### Update Your Site

```bash
# Make changes
git add .
git commit -m "Update priorities"
git push
# Wait 1-2 minutes for auto-deploy
```

## Method 4: Local Network Sharing (Testing Only)

### For Quick Team Demos

1. **Install Live Server Extension in VS Code**
   - Extensions → Search "Live Server" → Install

2. **Start Server**
   - Open `index.html` in VS Code
   - Right-click → "Open with Live Server"
   - Or click "Go Live" in status bar

3. **Share on Network**
   - Find your IP: `ipconfig` (Windows) or `ifconfig` (Mac/Linux)
   - Share URL: `http://YOUR_IP:5500/`
   - Team must be on same network

**Note:** This method only works while VS Code is running and you're on the same network. Use cloud deployment for persistent sharing.

## Verification Checklist

After deployment, test your site:

### Basic Functionality
- [ ] Site loads without errors (check browser console with F12)
- [ ] Mission section displays correctly
- [ ] Maturity scale shows 4 levels with icons
- [ ] "Explore CY26 H1 Priorities" button works
- [ ] Can select options in each step

### Game Flow
- [ ] First selection: Product (surface)
- [ ] Second selection: Endpoint
- [ ] Third selection: Content Type
- [ ] Fourth selection: Audience (if applicable)
- [ ] Auto-reveal shows current → target maturity
- [ ] Icons and colors display correctly

### Navigation
- [ ] "Explore another priority" resets the game
- [ ] Can click completed steps to backtrack (before reveal)
- [ ] Cannot backtrack after reveal
- [ ] History section shows recent explorations
- [ ] "Clear history" button works

### Responsive Design
- [ ] Resize browser window to test mobile view
- [ ] All content is readable on small screens
- [ ] Buttons are tappable on touch devices

### Performance
- [ ] Page loads in < 2 seconds
- [ ] No console errors or warnings
- [ ] Animations are smooth

## Troubleshooting

### "Failed to load data" error
- Check browser console for specific error
- Verify `data.json` is accessible: `https://your-url/data.json`
- Ensure files are served with correct MIME types

### Blank page
- Check browser console (F12)
- Verify all files are uploaded: `index.html`, `styles.css`, `game.js`, `engine.js`, `data.json`
- Try hard refresh: Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)

### Module import errors
- Ensure site is served via HTTP, not opened as `file://`
- Check that `game.js` has `type="module"` in script tag
- Verify `engine.js` is in same directory

### Styles not loading
- Check `styles.css` path in `index.html`
- Verify CSS file is uploaded and accessible
- Try hard refresh to clear cache

### Scenarios not filtering correctly
- Verify `data.json` has correct structure
- Check that scenarios were built from latest `spec.json`
- Look for JavaScript errors in console

## Cost Estimates

- **Azure Static Web Apps**: Free tier available (100 GB bandwidth/month)
- **Netlify**: Free tier available (100 GB bandwidth/month)
- **GitHub Pages**: Free for public repos
- **Live Server**: Free (local only)

For typical team usage (< 100 users), free tiers are sufficient.

## Security Notes

- Static sites have no backend, so no server-side vulnerabilities
- Data is public (visible in `data.json`)
- No authentication required by default
- Use Azure AD or Netlify Identity if auth needed

## Support

For issues with:
- **Azure deployment**: Check Azure Portal logs
- **Netlify deployment**: Check Netlify deploy logs
- **GitHub Pages**: Check repo Actions tab
- **Code issues**: Check browser console (F12)
