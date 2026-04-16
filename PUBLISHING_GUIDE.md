# Publishing Guide: "The Real Reason Software Jobs Disappeared"

## Step 1: Host the Interactive Version on GitHub Pages (Free)

### Quick Setup (5 minutes):

1. **Create a new GitHub repo:**
   - Go to https://github.com/new
   - Name it something like `software-jobs-analysis`
   - Make it **Public**
   - Click "Create repository"

2. **Upload the HTML file:**
   - Click "uploading an existing file" on the repo page
   - Drag `youtube_its_not_ai.html` into the upload area
   - **Rename it to `index.html`** (GitHub Pages needs this name)
   - Click "Commit changes"

3. **Enable GitHub Pages:**
   - Go to repo Settings → Pages (left sidebar)
   - Under "Source", select **Deploy from a branch**
   - Branch: **main**, folder: **/ (root)**
   - Click Save

4. **Your live URL** (available in ~1 minute):
   ```
   https://YOUR-USERNAME.github.io/software-jobs-analysis/
   ```

That's it. Free hosting, custom URL, works forever.

---

## Step 2: Publish on LinkedIn

### Option A: LinkedIn Article (Recommended — higher reach)
1. Go to LinkedIn → "Write article" (click the article icon, not regular post)
2. Copy/paste from `linkedin_article.md`
3. Replace `[LINK TO GITHUB PAGES]` with your actual GitHub Pages URL
4. Add a screenshot of the main chart as the cover image
5. Publish

### Option B: LinkedIn Post (shorter, more viral)
Use this condensed version:

```
Software job openings have collapsed 57% since 2022.

Everyone blames AI. But the data tells a different story.

I pulled 47 years of government data (BLS, JOLTS, Federal Reserve, NVCA).

Here's what I found:

📉 The crash started 5 months BEFORE ChatGPT launched
📈 Employment is still near all-time highs (2.4M workers)
💰 The Fed went from 0% to 5.3% — fastest tightening in 40 years
🏦 VC funding collapsed 57% — exactly matching the hiring decline

Every hiring crash in 47 years tracks interest rates, not technology.

The math: AI explains ~20% of the decline. Interest rates explain 80%.

This is the longest crash because rates have stayed high the longest.
Not because robots took our jobs.

Full interactive analysis with 47 years of charts:
👉 [YOUR GITHUB PAGES LINK]

#SoftwareEngineering #TechJobs #DataAnalysis #JobMarket
```

### Best Posting Strategy:
- **Post the short version first** (Option B) — LinkedIn's algorithm favors posts over articles
- **Link the article in the first comment** (not the post itself — links in posts get throttled)
- **Post between 7-9 AM Tuesday-Thursday** for maximum reach
- **Reply to every comment** in the first 2 hours (boosts distribution)

---

## Step 3: Other Platforms (Optional)

### Medium
1. Go to medium.com → "Write"
2. Paste the LinkedIn article content
3. Add the chart screenshots
4. Tag with: Data Science, Technology, Software Engineering, Economics
5. Submit to publications like "Towards Data Science" or "The Startup" for more reach

### Substack
1. Create a free Substack newsletter
2. Paste the article
3. Good for building a recurring audience if you plan to do more analysis

### X/Twitter Thread
Break into a thread:
- Tweet 1: Hook + main stat (57% decline)
- Tweet 2: Timeline showing crash preceded ChatGPT
- Tweet 3: Chart screenshot
- Tweet 4: The rate correlation
- Tweet 5: VC funding match (57% = 57%)
- Tweet 6: Encouragement for developers
- Tweet 7: Link to full interactive version

### Hacker News
- Title: "Software Job Openings Down 57% — 47 Years of Data Shows It's Interest Rates, Not AI"
- Submit the GitHub Pages link
- Best posted between 8-10 AM ET on weekdays

### Reddit
- Post to r/programming, r/cscareerquestions, r/dataisbeautiful
- r/dataisbeautiful especially loves interactive chart posts

---

## Taking Chart Screenshots (for platforms that don't support interactive HTML)

### Method 1: Browser screenshot
1. Open the GitHub Pages URL in Chrome
2. Press F12 → click the device toolbar → set to 1920x1080
3. Right-click each chart → "Capture node screenshot"

### Method 2: Use the browser print
1. Open the page → Ctrl+P → Save as PDF
2. Crop charts from the PDF

Save these as:
- `chart_four_forces.png` — The main 4-layer chart
- `chart_correlation.png` — Interest rates vs openings (inverted)
- `chart_vc_funding.png` — VC vs hiring

Use these as images in LinkedIn articles, Medium posts, and tweets.
