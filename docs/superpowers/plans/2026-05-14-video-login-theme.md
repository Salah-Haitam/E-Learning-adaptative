# Video Login Theme Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the login page background with an animated video converted from Alcove JSON, extract dominant colors, and apply them to the platform's theme system.

**Architecture:** Three independent phases executed sequentially: (1) Video conversion & placement, (2) Color extraction & CSS updates, (3) HTML/CSS login page modifications & testing.

**Tech Stack:** HTML5 `<video>`, CSS3 custom properties, no new dependencies.

---

## File Structure

**Files to Create:**
- `frontend/assets/videos/login-hero.mp4` — Converted video file

**Files to Modify:**
- `frontend/assets/css/main.css` — Update CSS theme variables
- `frontend/pages/login.html` — Add video element and adjust layout

**Reference Files (no changes):**
- `data/alcove_hero_remix_scene.json` — Source animation file (for reference/future conversion)
- `frontend/assets/js/theme.js` — Existing theme logic (no changes needed)

---

## Task Breakdown

### Task 1: Create Videos Directory

**Files:**
- Create: `frontend/assets/videos/` (directory)

- [ ] **Step 1: Create the videos directory**

Run the following command:

```powershell
New-Item -ItemType Directory -Force -Path "c:\Users\Chouaib\Desktop\elearning\frontend\assets\videos"
```

Expected: Directory created successfully (or already exists).

---

### Task 2: Convert Alcove JSON to MP4 Video

**Files:**
- Source: `c:\Users\Chouaib\Downloads\alcove_hero_remix_scene.json`
- Output: `frontend/assets/videos/login-hero.mp4`

**Conversion Specifications:**
- Format: MP4 (H.264 codec)
- Resolution: 720x450px
- Frame Rate: 15fps
- Audio: None (muted)
- Duration: 3-8 seconds loop-friendly

- [ ] **Step 1: Choose conversion method and convert the file**

**Choose ONE of these options:**

**Option A: Use Alcove Native Export (if you have Alcove account)**
1. Open the JSON file in Alcove web editor
2. Click "Export" → "MP4"
3. Set resolution to 720x450, frame rate to 15fps
4. Download the file and save as `frontend/assets/videos/login-hero.mp4`

**Option B: Use Online Converter**
1. Go to an online Alcove-to-MP4 converter (search "alcove json to mp4 converter")
2. Upload `alcove_hero_remix_scene.json`
3. Set format to MP4, resolution 720x450px, 15fps
4. Download and save as `frontend/assets/videos/login-hero.mp4`

**Option C: Use FFmpeg (if you have animation frames extracted)**
```bash
ffmpeg -framerate 15 -i "frame-%d.png" -c:v libx264 -pix_fmt yuv420p "frontend/assets/videos/login-hero.mp4"
```

**After conversion:**
- Place the resulting MP4 file at: `frontend/assets/videos/login-hero.mp4`
- File size should be reasonable (< 5MB for optimal loading)

---

### Task 3: Extract Dominant Colors from Video

**Files:**
- Source: `frontend/assets/videos/login-hero.mp4` (just converted)
- Target: Note colors for Task 4

- [ ] **Step 1: Play the video and identify dominant colors**

1. Open `frontend/assets/videos/login-hero.mp4` in a video player or web browser
2. Watch the video 2-3 times to identify the most prominent colors
3. Use a color picker tool (choose one):
   - **Online:** Use Google's eyedropper (right-click image → Inspect → pick color)
   - **Figma:** Upload a screenshot and use the color picker
   - **Desktop:** Use a color picker app (e.g., Windows PowerToys Color Picker)
4. Extract the following colors:
   - **Primary Color:** The most prominent solid color (main theme color)
   - **Accent Color:** Secondary highlight color for contrast
   - **Optional Tertiary:** Supporting color for depth (optional)

- [ ] **Step 2: Document the extracted colors**

Once extracted, note the colors in HEX format. Example:
```
Primary:   #7c3aed  (purple-blue)
Accent:    #3b82f6  (bright blue)
Tertiary:  #ec4899  (pink - optional)
```

You will use these in Task 4.

---

### Task 4: Update CSS Theme Variables

**Files:**
- Modify: `frontend/assets/css/main.css:1-200` (theme variable section)

- [ ] **Step 1: Read the current main.css file**

Read the file to see current theme variables and color values.

- [ ] **Step 2: Locate the `:root[data-theme="dark"]` section**

Find the dark theme CSS variables block (look for `--gradient-primary-90`, `--accent-color`, etc.)

- [ ] **Step 3: Update dark theme colors**

Replace the existing color values with your extracted colors:

```css
:root[data-theme="dark"] {
  --gradient-primary-90: #7c3aed;    /* REPLACE with your primary color */
  --accent-color: #3b82f6;           /* REPLACE with your accent color */
  --bg-primary: rgba(15, 23, 42, 0.85);
  --text-primary: #f1f5f9;
  /* Keep other variables unchanged */
}
```

- [ ] **Step 4: Locate the `:root[data-theme="light"]` section**

Find the light theme CSS variables block.

- [ ] **Step 5: Update light theme colors**

Replace the existing color values with the same extracted colors:

```css
:root[data-theme="light"] {
  --gradient-primary-90: #7c3aed;    /* REPLACE with your primary color */
  --accent-color: #3b82f6;           /* REPLACE with your accent color */
  --bg-primary: rgba(248, 250, 252, 0.95);
  --text-primary: #0f172a;
  /* Keep other variables unchanged */
}
```

**Note:** Both dark and light themes use the same extracted colors for consistency.

- [ ] **Step 6: Verify no syntax errors**

Check that all CSS braces are balanced and commas are in place.

---

### Task 5: Add Video Styling to CSS

**Files:**
- Modify: `frontend/assets/css/main.css` (add new styles at end)

- [ ] **Step 1: Add video element CSS**

Add the following CSS rules to `main.css` (at the end of the file):

```css
/* Login Hero Video Background */
.login-hero-video {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: -1;
}

/* Adjust body for video background */
body {
  position: relative;
  overflow: hidden;
}

/* Ensure auth-wrap is above video */
.auth-wrap {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

/* Form card styling for video background */
.auth-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: none;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
}

/* Dark theme form card */
:root[data-theme="dark"] .auth-card {
  background: rgba(15, 23, 42, 0.95);
}
```

- [ ] **Step 2: Verify CSS is valid**

Check for syntax errors (missing semicolons, braces, etc.)

---

### Task 6: Add Video Element to Login HTML

**Files:**
- Modify: `frontend/pages/login.html` (add video before auth-wrap)

- [ ] **Step 1: Read the current login.html file**

Review the existing HTML structure.

- [ ] **Step 2: Add video element before auth-wrap**

Insert this code right after the opening `<body>` tag (before the `<div class="auth-wrap">`):

```html
<video 
  autoplay 
  loop 
  muted 
  playsinline 
  class="login-hero-video"
>
  <source src="/assets/videos/login-hero.mp4" type="video/mp4">
  <!-- Fallback gradient for unsupported browsers -->
</video>
```

**Result:** The HTML should look like:
```html
<body>
<video 
  autoplay 
  loop 
  muted 
  playsinline 
  class="login-hero-video"
>
  <source src="/assets/videos/login-hero.mp4" type="video/mp4">
</video>

<div class="auth-wrap">
  <!-- existing form content -->
</div>
```

- [ ] **Step 3: Verify HTML structure**

Ensure the video element is properly placed and all tags are closed correctly.

---

### Task 7: Test on Desktop Browser

**Files:**
- Test: `frontend/pages/login.html`
- Assets: `frontend/assets/videos/login-hero.mp4`

- [ ] **Step 1: Open login page in browser**

Navigate to: `http://localhost:8080/pages/login.html` (or your development server URL)

Expected: Video plays as full-screen background behind the login form.

- [ ] **Step 2: Verify video behavior**

✓ Video autoplays when page loads  
✓ Video loops seamlessly (no pause between loops)  
✓ Video fills entire viewport (no black bars)  
✓ Login form is visible and readable on top  
✓ No console errors (press F12 → Console tab)

- [ ] **Step 3: Test theme toggle**

1. Click the theme toggle button (top right, sun/moon icon)
2. Verify dark/light theme switches
3. Verify extracted colors apply to buttons and text
4. Verify form card background changes appropriately

- [ ] **Step 4: Check responsiveness (desktop)**

1. Resize browser window to different widths (1920px, 1024px, 768px)
2. Verify video scales correctly
3. Verify form stays centered
4. Verify text remains readable

---

### Task 8: Test on Mobile Browser

**Files:**
- Test: `frontend/pages/login.html` (same as Task 7)

- [ ] **Step 1: Open login page on mobile device**

Use phone or mobile emulator to navigate to login page.

Expected: Video plays inline (not in fullscreen) due to `playsinline` attribute.

- [ ] **Step 2: Verify mobile video behavior**

✓ Video displays without opening fullscreen modal  
✓ Video loops smoothly on mobile  
✓ Login form is fully visible and tappable  
✓ Theme toggle works on mobile  
✓ Buttons are large enough to tap (min 44x44px)

- [ ] **Step 3: Test landscape orientation**

1. Rotate phone to landscape
2. Verify video scales correctly
3. Verify form remains centered and readable
4. Verify no content overflow

---

### Task 9: Verify Form Readability

**Files:**
- Visual inspection: `frontend/pages/login.html`

- [ ] **Step 1: Check contrast ratios**

1. Open login page
2. Use browser DevTools → Accessibility → Color Contrast Analyzer (or similar)
3. Check form text contrast against video background:
   - Labels should have WCAG AA contrast (4.5:1 minimum)
   - Buttons should have clear contrast

- [ ] **Step 2: Test with different video content**

Play the video multiple times and verify:
✓ Form is readable at all points during video playback  
✓ Background doesn't flash or cause readability issues  
✓ Form card shadow (`box-shadow: 0 20px 60px`) provides sufficient depth

---

### Task 10: Test Color Application on Other Pages

**Files:**
- Test: All pages that use `--gradient-primary-90` or `--accent-color`

- [ ] **Step 1: Navigate to dashboard**

Open: `http://localhost:8080/pages/dashboard_apprenant.html`

Verify: Primary and accent colors display correctly (buttons, links, gradients match video theme)

- [ ] **Step 2: Navigate to courses page**

Open: `http://localhost:8080/pages/cours.html`

Verify: Colors consistent across the platform

- [ ] **Step 3: Check register page**

Open: `http://localhost:8080/pages/register.html`

Verify: If register page also has a form card, styling is consistent and readable

**Expected:** Extracted colors should be applied consistently across all pages using the CSS variables.

---

### Task 11: Final Cross-Browser Testing

**Files:**
- Test: `frontend/pages/login.html`

- [ ] **Step 1: Test in Chrome**

Open login page in Chrome.  
Verify: Video plays, theme works, form readable.

- [ ] **Step 2: Test in Firefox**

Open login page in Firefox.  
Verify: Same as Chrome.

- [ ] **Step 3: Test in Safari (if available)**

Open login page in Safari.  
Verify: Video plays (H.264 codec supported), form readable.

- [ ] **Step 4: Test in Edge**

Open login page in Edge.  
Verify: Same as Chrome.

---

### Task 12: Verify No Console Errors

**Files:**
- All modified files: `login.html`, `main.css`

- [ ] **Step 1: Open DevTools Console**

Press F12 → Console tab in browser

- [ ] **Step 2: Check for errors**

Reload page and verify:
✓ No 404 errors for `/assets/videos/login-hero.mp4`  
✓ No JavaScript errors related to theme  
✓ No CSS warnings (varies by browser)

**Expected:** Console should be clean (no red error messages).

---

### Task 13: Performance Check (Optional but Recommended)

**Files:**
- `frontend/assets/videos/login-hero.mp4`

- [ ] **Step 1: Check video file size**

Run:
```powershell
(Get-Item "c:\Users\Chouaib\Desktop\elearning\frontend\assets\videos\login-hero.mp4").Length / 1MB
```

Expected: File should be < 5MB for reasonable page load time. If > 10MB, consider re-encoding at lower bitrate.

- [ ] **Step 2: Monitor page load time**

Open DevTools → Network tab.  
Reload page and check:
✓ Video load time acceptable (< 3 seconds)  
✓ Total page load time not significantly increased

**Note:** This step is optional — video loads after page renders, so it doesn't block initial page display.

---

### Task 14: Final Git Commit

**Files:**
- Created: `frontend/assets/videos/login-hero.mp4`
- Modified: `frontend/assets/css/main.css`
- Modified: `frontend/pages/login.html`

- [ ] **Step 1: Stage files**

```powershell
git add frontend/assets/css/main.css frontend/pages/login.html frontend/assets/videos/login-hero.mp4
```

- [ ] **Step 2: Create commit**

```powershell
git commit -m "feat: add video background to login page with extracted theme colors

- Convert Alcove animation to MP4 video background
- Extract dominant colors from video for theme
- Update CSS variables for consistent branding
- Add video element to login.html with fallback gradient
- Responsive design for desktop and mobile"
```

- [ ] **Step 3: Verify commit**

```powershell
git log -1 --oneline
```

Expected: Latest commit shows your feature with all files listed.

---

## Checklist for Completion

- [ ] Task 1: Videos directory created
- [ ] Task 2: Video file converted and placed
- [ ] Task 3: Colors extracted from video
- [ ] Task 4: CSS theme variables updated
- [ ] Task 5: Video styling CSS added
- [ ] Task 6: Video element added to HTML
- [ ] Task 7: Desktop browser testing passed
- [ ] Task 8: Mobile browser testing passed
- [ ] Task 9: Form readability verified
- [ ] Task 10: Colors applied across all pages
- [ ] Task 11: Cross-browser testing passed
- [ ] Task 12: No console errors
- [ ] Task 13: Performance check passed (optional)
- [ ] Task 14: Changes committed to git

---

## Success Criteria

✅ Video displays full-screen behind login form  
✅ Video autoplays and loops seamlessly  
✅ Extracted colors applied to theme  
✅ Form readable on desktop and mobile  
✅ Dark/light theme toggle works  
✅ No console errors  
✅ All changes committed  
