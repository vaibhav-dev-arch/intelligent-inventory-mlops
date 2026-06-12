#!/bin/bash
# Script to record the HTML presentation as a video
# Requires: OBS Studio or similar screen recording software

echo "📹 Video Recording Setup"
echo "======================"
echo ""
echo "This script helps you record the HTML presentation as a video."
echo ""
echo "Option 1: Manual Recording"
echo "  1. Open video_presentation.html in a browser"
echo "  2. Use screen recording software (OBS, QuickTime, etc.)"
echo "  3. Navigate through slides and record"
echo ""
echo "Option 2: Automated Recording (requires Playwright)"
echo "  Install Playwright: npm install -g playwright"
echo "  Then run: python record_video_automated.py"
echo ""
echo "Option 3: Use online tools"
echo "  - Loom: https://loom.com"
echo "  - Screencastify: https://screencastify.com"
echo "  - Camtasia: https://techsmith.com/camtasia.html"
echo ""

# Check if video_presentation.html exists
if [ -f "video_presentation.html" ]; then
    echo "✅ Found video_presentation.html"
    echo ""
    echo "Opening in default browser..."
    
    # Open in browser (macOS)
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open video_presentation.html
    # Linux
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open video_presentation.html 2>/dev/null || firefox video_presentation.html
    # Windows
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        start video_presentation.html
    fi
    
    echo ""
    echo "📝 Recording Tips:"
    echo "  - Set browser to fullscreen (F11)"
    echo "  - Use arrow keys to navigate slides"
    echo "  - Record at 1920x1080 resolution"
    echo "  - Speak clearly and pause between slides"
    echo "  - Recommended: 10-15 seconds per slide"
    echo ""
else
    echo "❌ video_presentation.html not found!"
    echo "   Run: python create_video.py"
    exit 1
fi

