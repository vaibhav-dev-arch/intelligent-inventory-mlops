# Video Creation Guide

## 📹 How to Create a Video from the Presentation

I've created an interactive HTML presentation that you can record as a video. Here are several methods:

---

## Method 1: Manual Screen Recording (Recommended)

### Step 1: Open the Presentation
```bash
# The presentation will open automatically, or you can:
open video_presentation.html
```

### Step 2: Use Screen Recording Software

**macOS:**
- **QuickTime Player** (built-in):
  1. Open QuickTime Player
  2. File → New Screen Recording
  3. Click Record
  4. Navigate through slides (use arrow keys)
  5. Stop recording

- **OBS Studio** (free, professional):
  1. Download from https://obsproject.com
  2. Set up a Display Capture source
  3. Start recording
  4. Navigate through slides

**Windows:**
- **Windows Game Bar** (built-in):
  - Press `Win + G`
  - Click Record
  - Navigate through slides

- **OBS Studio** (same as macOS)

**Linux:**
- **OBS Studio** or **SimpleScreenRecorder**

### Step 3: Navigate Through Slides
- **Arrow Keys**: Left/Right to navigate
- **Space Bar**: Next slide
- **Buttons**: Click Previous/Next buttons at bottom

### Step 4: Recording Tips
- Set browser to fullscreen (F11)
- Record at 1920x1080 resolution
- Spend 10-15 seconds per slide
- Speak clearly and explain each slide
- Pause between slides for transitions

---

## Method 2: Automated Recording with Playwright

### Prerequisites
```bash
# Install Node.js and Playwright
npm install -g playwright
playwright install chromium
```

### Run Automated Recording
```bash
python record_video_automated.py
```

This will:
- Open a browser automatically
- Navigate through all slides
- Record the presentation
- Save video to `./video_output/`

**Note:** Each slide is shown for 10 seconds. Adjust timing in the script if needed.

---

## Method 3: Online Recording Tools

### Loom (Recommended)
1. Go to https://loom.com
2. Install browser extension
3. Click Loom icon
4. Select "Screen + Camera"
5. Open `video_presentation.html`
6. Record while navigating slides

### Screencastify
1. Install from Chrome Web Store
2. Click extension icon
3. Select "Browser Tab"
4. Open presentation and record

### Camtasia
1. Professional screen recording software
2. Record the presentation
3. Edit and add narration
4. Export as video

---

## Method 4: Using OBS Studio (Professional)

### Setup OBS for Presentation Recording

1. **Add Display Capture Source**
   - Sources → Add → Display Capture
   - Select your monitor

2. **Set Canvas Size**
   - Settings → Video
   - Base Canvas: 1920x1080
   - Output: 1920x1080

3. **Add Audio**
   - Add Audio Input Capture for microphone
   - Add Audio Output Capture for system sounds

4. **Start Recording**
   - Click "Start Recording"
   - Navigate through slides
   - Click "Stop Recording"

5. **Output Location**
   - Settings → Output
   - Recording Path: Choose your folder

---

## Presentation Structure

The presentation has **20 slides** covering:

1. Title Slide
2. System Overview
3. Architecture
4. Data Flow
5. Model Training Pipeline
6. ML Models
7. Demand Forecasting
8. Inventory Optimization
9. Model Monitoring
10. API Endpoints
11. Use Cases
12. Key Benefits
13. MLOps Benefits
14. Getting Started
15. System Status
16. Component Details
17. Performance Metrics
18. Technology Stack
19. Key Takeaways
20. Thank You

**Total Duration:** ~3-4 minutes (10 seconds per slide) or longer with narration

---

## Customization

### Change Slide Duration
Edit `video_presentation.html` and modify:
```javascript
const secondsPerSlide = 10; // Change this value
```

### Add Auto-Advance
Uncomment this line in the HTML:
```javascript
setInterval(nextSlide, 10000); // Auto-advance every 10 seconds
```

### Customize Colors
Edit the CSS in `video_presentation.html`:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

---

## Video Export Settings

### Recommended Settings:
- **Resolution**: 1920x1080 (Full HD)
- **Frame Rate**: 30 fps
- **Format**: MP4 (H.264)
- **Bitrate**: 5-10 Mbps
- **Audio**: 48 kHz, 128 kbps

### OBS Settings:
- Encoder: x264
- Rate Control: CBR
- Bitrate: 5000 Kbps
- Keyframe Interval: 2
- CPU Usage: veryfast

---

## Adding Narration

### Option 1: Record While Presenting
- Use OBS or QuickTime with microphone
- Speak while navigating slides
- Record everything in one take

### Option 2: Add Narration Later
- Record video first (silent)
- Import into video editor (iMovie, Premiere, etc.)
- Add voiceover track
- Sync with slides

### Option 3: Use Text-to-Speech
- Use the VIDEO_SCRIPT.md as script
- Convert to audio with TTS tools
- Add to video in post-production

---

## Quick Start Commands

```bash
# 1. Create the presentation (already done)
python create_video.py

# 2. Open presentation
open video_presentation.html  # macOS
# or
xdg-open video_presentation.html  # Linux
# or
start video_presentation.html  # Windows

# 3. Record manually with QuickTime/OBS

# OR use automated recording
python record_video_automated.py
```

---

## Troubleshooting

### Browser doesn't open
```bash
# macOS
open video_presentation.html

# Linux
firefox video_presentation.html
# or
google-chrome video_presentation.html

# Windows
start video_presentation.html
```

### Slides not advancing
- Check browser console for errors (F12)
- Ensure JavaScript is enabled
- Try a different browser

### Video quality issues
- Record at native resolution (1920x1080)
- Use high bitrate (5-10 Mbps)
- Ensure browser is in fullscreen

### Audio not recording
- Check microphone permissions
- Test audio input in OBS
- Use external microphone for better quality

---

## Final Tips

1. **Practice First**: Navigate through slides before recording
2. **Use Script**: Refer to VIDEO_SCRIPT.md for narration
3. **Good Lighting**: If recording with camera, ensure good lighting
4. **Clear Audio**: Use a good microphone for narration
5. **Edit Later**: Record first, edit and add effects later
6. **Multiple Takes**: Don't hesitate to re-record if needed

---

## Output Files

After recording, you'll have:
- `video_presentation.html` - Interactive presentation
- `your_video.mp4` - Final video file (after recording)

Optional:
- `./video_output/` - Automated recording output (if using Playwright)

---

## Need Help?

- Check the presentation in browser first
- Test navigation with arrow keys
- Review VIDEO_SCRIPT.md for content
- Refer to SYSTEM_EXPLANATION.md for details

Happy recording! 🎬

