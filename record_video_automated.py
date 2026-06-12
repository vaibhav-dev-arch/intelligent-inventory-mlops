"""
Automated video recording script using Playwright
Requires: playwright (npm install -g playwright)
"""
import subprocess
import sys
import os
from pathlib import Path

def check_playwright():
    """Check if Playwright is installed."""
    try:
        result = subprocess.run(['playwright', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return True
    except FileNotFoundError:
        pass
    return False

def install_playwright():
    """Install Playwright."""
    print("Installing Playwright...")
    try:
        subprocess.run(['npm', 'install', '-g', 'playwright'], check=True)
        subprocess.run(['playwright', 'install', 'chromium'], check=True)
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install Playwright")
        return False

def create_playwright_script():
    """Create a Playwright script to record the presentation."""
    script = """
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
    const browser = await chromium.launch({
        headless: false,
        args: ['--start-fullscreen']
    });
    
    const context = await browser.newContext({
        viewport: { width: 1920, height: 1080 },
        recordVideo: {
            dir: './video_output/',
            size: { width: 1920, height: 1080 }
        }
    });
    
    const page = await context.newPage();
    
    // Load the HTML presentation
    const htmlPath = path.resolve(__dirname, 'video_presentation.html');
    await page.goto(`file://${htmlPath}`);
    
    // Wait for page to load
    await page.waitForTimeout(2000);
    
    // Navigate through slides
    const totalSlides = 20; // Update based on your presentation
    const secondsPerSlide = 10;
    
    for (let i = 0; i < totalSlides; i++) {
        console.log(`Recording slide ${i + 1}/${totalSlides}...`);
        
        // Wait for slide duration
        await page.waitForTimeout(secondsPerSlide * 1000);
        
        // Move to next slide (if not last)
        if (i < totalSlides - 1) {
            await page.keyboard.press('ArrowRight');
            await page.waitForTimeout(500); // Transition time
        }
    }
    
    // Close browser
    await browser.close();
    
    console.log('✅ Video recording complete!');
    console.log('   Check ./video_output/ for the video file');
})();
"""
    
    script_path = Path(__file__).parent / "record_presentation.js"
    with open(script_path, 'w') as f:
        f.write(script)
    
    return script_path

def main():
    print("=" * 60)
    print("Automated Video Recording with Playwright")
    print("=" * 60)
    print()
    
    if not check_playwright():
        print("❌ Playwright not found")
        print("   Installing Playwright...")
        if not install_playwright():
            print("\n⚠️  Please install Playwright manually:")
            print("   npm install -g playwright")
            print("   playwright install chromium")
            return
    else:
        print("✅ Playwright is installed")
    
    if not Path("video_presentation.html").exists():
        print("❌ video_presentation.html not found!")
        print("   Run: python create_video.py first")
        return
    
    print("\n📝 Creating Playwright script...")
    script_path = create_playwright_script()
    print(f"✅ Created: {script_path}")
    
    print("\n🎬 Starting video recording...")
    print("   This will open a browser and record the presentation")
    print("   Duration: ~3-4 minutes (10 seconds per slide)")
    print()
    
    try:
        subprocess.run(['node', str(script_path)], check=True)
        print("\n✅ Video recording complete!")
        print("   Check ./video_output/ for the video file")
    except subprocess.CalledProcessError:
        print("\n❌ Recording failed")
        print("   Try manual recording instead (see record_video.sh)")

if __name__ == "__main__":
    main()

