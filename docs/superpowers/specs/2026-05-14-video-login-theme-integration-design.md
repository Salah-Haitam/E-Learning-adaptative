# Video Login Theme Integration Design

**Date:** 2026-05-14  
**Project:** EduAI E-Learning Platform  
**Feature:** Alcove Animation Video Background + Dynamic Theme Colors  
**Approach:** Convert Alcove JSON to MP4 + Manual Color Extraction

---

## Executive Summary

Replace the static login page background with an animated video converted from the Alcove JSON design file (`alcove_hero_remix_scene.json`). Extract dominant colors from the video to update the platform's primary and accent colors, creating a cohesive visual experience that ties the login interface directly to the brand animation.

---

## Architecture

### High-Level Flow

```
alcove_hero_remix_scene.json
         ↓
    [Convert to MP4]
         ↓
frontend/assets/videos/login-hero.mp4
         ↓
    [Extract Colors]
         ↓
Update CSS theme variables (--gradient-primary-90, --accent-color, etc.)
         ↓
Apply to login.html + entire theme system
```

### Component Breakdown

| Component | Purpose | Location |
|-----------|---------|----------|
| **Video File** | Animated background for login | `frontend/assets/videos/login-hero.mp4` |
| **CSS Variables** | Theming system (colors, gradients) | `frontend/assets/css/main.css` |
| **HTML Structure** | Login page with video background | `frontend/pages/login.html` |
| **JavaScript** | Theme application logic | `frontend/assets/js/theme.js` (existing) |

---

## File Organization

```
elearning/
├── frontend/
│   ├── assets/
│   │   ├── videos/
│   │   │   └── login-hero.mp4              ← NEW: Converted video
│   │   ├── css/
│   │   │   └── main.css                    ← MODIFY: Update theme variables
│   │   └── js/
│   │       └── theme.js                    ← No changes needed
│   ├── pages/
│   │   └── login.html                      ← MODIFY: Add video background
│   └── ...
├── data/
│   └── alcove_hero_remix_scene.json        ← SOURCE: Store for reference
└── docs/
    └── superpowers/
        └── specs/
            └── 2026-05-14-video-login-theme-integration-design.md
```

---

## Video Setup

### Video Conversion

**Source:** `alcove_hero_remix_scene.json` (Alcove animation)  
**Target:** `frontend/assets/videos/login-hero.mp4`  
**Specifications:**
- Format: MP4 (H.264 codec for wide compatibility)
- Resolution: 720x450px (original dimensions)
- Duration: Loop-friendly (typically 3-8 seconds)
- Frame Rate: 15fps (from JSON: "fr":15)
- Audio: None (muted)
- Encoding: Progressive playback optimized

**Conversion Options:**
1. **Alcove Native Export** — Use Alcove's built-in MP4 export
2. **Online Converter** — Upload JSON to an Alcove-to-video converter
3. **FFmpeg** — If animation frames available: `ffmpeg -framerate 15 -i frame-%d.png -c:v libx264 login-hero.mp4`

### Video Integration in HTML

**Element Structure:**
```html
<video 
  autoplay 
  loop 
  muted 
  playsinline 
  class="login-hero-video"
>
  <source src="/assets/videos/login-hero.mp4" type="video/mp4">
</video>
```

**CSS Styling:**
```css
.login-hero-video {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: -1;
}
```

---

## Theme Color Extraction & Application

### Color Extraction Process

**Method:** Manual extraction from video  
**Steps:**
1. Play the video in a browser or video editor
2. Capture 1-2 key frames showing dominant colors
3. Use a color picker tool (e.g., Figma, online eyedropper) to identify:
   - **Primary Color:** Most prominent solid color
   - **Accent Color:** Secondary highlight color
   - **Optional Tertiary:** Supporting color for depth

**Example Output (hypothetical):**
- Primary: `#7c3aed` (purple-blue)
- Accent: `#3b82f6` (bright blue)
- Tertiary: `#ec4899` (pink highlight)

### CSS Variable Updates

**File:** `frontend/assets/css/main.css`

**Current Theme Variables (example):**
```css
:root[data-theme="dark"] {
  --gradient-primary-90: #6366f1;
  --accent-color: #818cf8;
  --bg-primary: #0f172a;
  --text-primary: #f1f5f9;
}

:root[data-theme="light"] {
  --gradient-primary-90: #4f46e5;
  --accent-color: #818cf8;
  --bg-primary: #f8fafc;
  --text-primary: #0f172a;
}
```

**Updated Variables (after color extraction):**
```css
:root[data-theme="dark"] {
  --gradient-primary-90: #7c3aed;      /* Extracted primary */
  --accent-color: #3b82f6;             /* Extracted accent */
  --bg-primary: rgba(15, 23, 42, 0.85);
  --text-primary: #f1f5f9;
}

:root[data-theme="light"] {
  --gradient-primary-90: #7c3aed;
  --accent-color: #3b82f6;
  --bg-primary: rgba(248, 250, 252, 0.95);
  --text-primary: #0f172a;
}
```

**Impact Areas:**
- Logo gradient text
- Primary buttons (login button)
- Form borders on focus
- Links and interactive elements
- Dark/light theme toggle icon

---

## Login Page Implementation

### Current State
- Simple centered form card
- Minimal background
- Bootstrap styling + custom CSS

### New State
- Full-viewport video background
- Form card centered on top
- Semi-transparent form background for readability
- No dark overlay (per design decision)

### HTML Changes

**Add video element before form:**
```html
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
  <!-- existing form structure -->
</div>
```

### CSS Changes

**Adjust layout for video background:**
```css
body {
  position: relative;
  overflow: hidden;
}

.login-hero-video {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: -1;
}

.auth-wrap {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

.auth-card {
  background: rgba(255, 255, 255, 0.95);  /* Light theme */
  /* OR for dark theme: rgba(15, 23, 42, 0.95); */
  backdrop-filter: none;  /* No blur - keeping it clean */
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
}
```

---

## Error Handling & Fallbacks

### Video Fallback
If video fails to load:
```html
<video autoplay loop muted playsinline class="login-hero-video">
  <source src="/assets/videos/login-hero.mp4" type="video/mp4">
  <source src="/assets/videos/login-hero.webm" type="video/webm">
  <!-- Fallback to solid color if video not supported -->
</video>

<style>
body {
  background: linear-gradient(135deg, #7c3aed, #3b82f6);
}
</style>
```

### Browser Compatibility
- Modern browsers (Chrome, Firefox, Safari, Edge): Full support
- Mobile browsers: `playsinline` attribute ensures video plays inline
- No sound = better mobile experience

---

## Testing Checklist

- [ ] Video converts successfully to MP4
- [ ] Video plays on login page (desktop + mobile)
- [ ] Colors extracted and applied correctly
- [ ] Form readability maintained over video
- [ ] Dark/light theme toggle works with new colors
- [ ] Video loops smoothly
- [ ] No console errors
- [ ] Responsive design maintained
- [ ] Video doesn't break other pages (if theme colors are used globally)

---

## Success Criteria

✅ Video displays as full background on login page  
✅ Video loops smoothly without pause  
✅ Extracted colors applied to theme  
✅ Form remains readable and centered  
✅ Mobile responsive  
✅ Dark/light theme still works  
✅ No performance degradation  

---

## Dependencies & Tools

**Conversion Tools (pick one):**
- Alcove native export
- FFmpeg (if frames available)
- Online Alcove-to-MP4 converter

**No new npm packages required** — uses native HTML5 `<video>` element

---

## Timeline

1. **Convert Video** (5-10 min)
2. **Extract Colors** (5 min)
3. **Update CSS** (5-10 min)
4. **Modify HTML** (5 min)
5. **Test** (10-15 min)

**Total: ~30-50 minutes**
