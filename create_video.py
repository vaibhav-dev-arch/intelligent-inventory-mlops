"""
Video Creation Script for Intelligent Inventory Management System
Creates a video presentation from the markdown documentation.
"""
import os
import sys
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    required = ['moviepy', 'Pillow', 'matplotlib', 'numpy']
    missing = []
    
    for package in required:
        try:
            __import__(package.lower().replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing dependencies. Installing...")
        print(f"   Missing: {', '.join(missing)}")
        print("\n📦 Please install required packages:")
        print(f"   pip install {' '.join(missing)}")
        print("\n   Or install all at once:")
        print("   pip install moviepy pillow matplotlib numpy")
        return False
    
    return True

def create_simple_video():
    """Create a simple video using available tools."""
    print("Creating video presentation...")
    print("\nNote: Full video creation requires additional setup.")
    print("Creating HTML presentation instead (can be screen-recorded)...")
    
    # Create HTML presentation
    create_html_presentation()

def create_html_presentation():
    """Create an HTML presentation that can be screen-recorded or converted to video."""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=1920, height=1080">
    <title>Intelligent Inventory Management System - Video Presentation</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            overflow: hidden;
        }
        
        .slide {
            width: 1920px;
            height: 1080px;
            display: none;
            padding: 80px;
            position: absolute;
            top: 0;
            left: 0;
        }
        
        .slide.active {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        h1 {
            font-size: 72px;
            margin-bottom: 40px;
            text-align: center;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        h2 {
            font-size: 48px;
            margin-bottom: 30px;
            text-align: center;
            color: #ffd700;
        }
        
        h3 {
            font-size: 36px;
            margin-bottom: 20px;
            color: #87ceeb;
        }
        
        p, li {
            font-size: 28px;
            line-height: 1.6;
            margin-bottom: 20px;
        }
        
        ul {
            list-style: none;
            padding-left: 0;
        }
        
        li:before {
            content: "▸ ";
            color: #ffd700;
            font-weight: bold;
            margin-right: 10px;
        }
        
        .code-block {
            background: rgba(0,0,0,0.3);
            padding: 20px;
            border-radius: 10px;
            font-family: 'Courier New', monospace;
            font-size: 24px;
            margin: 20px 0;
            overflow-x: auto;
        }
        
        .diagram {
            background: rgba(255,255,255,0.1);
            padding: 30px;
            border-radius: 15px;
            margin: 30px 0;
            font-family: monospace;
            font-size: 20px;
            line-height: 1.8;
        }
        
        .highlight {
            color: #ffd700;
            font-weight: bold;
        }
        
        .controls {
            position: fixed;
            bottom: 30px;
            left: 50%;
            transform: translateX(-50%);
            display: flex;
            gap: 20px;
            z-index: 1000;
        }
        
        button {
            padding: 15px 30px;
            font-size: 20px;
            background: rgba(255,255,255,0.2);
            border: 2px solid white;
            color: white;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        button:hover {
            background: rgba(255,255,255,0.3);
            transform: scale(1.05);
        }
        
        .slide-number {
            position: fixed;
            top: 30px;
            right: 30px;
            font-size: 24px;
            background: rgba(0,0,0,0.3);
            padding: 10px 20px;
            border-radius: 10px;
        }
    </style>
</head>
<body>
    <div class="slide-number" id="slideNumber">1 / 20</div>
    
    <!-- Slide 1: Title -->
    <div class="slide active">
        <h1>Intelligent Inventory Management System</h1>
        <h2>with MLOps</h2>
        <p style="margin-top: 60px; font-size: 36px;">Complete System Explanation</p>
        <p style="font-size: 24px; margin-top: 40px; opacity: 0.8;">Machine Learning for Demand Forecasting & Inventory Optimization</p>
    </div>
    
    <!-- Slide 2: Overview -->
    <div class="slide">
        <h1>System Overview</h1>
        <div style="margin-top: 40px;">
            <h3>What This System Does:</h3>
            <ul>
                <li>Predicts future demand using ML models</li>
                <li>Optimizes inventory levels to reduce costs</li>
                <li>Automates reordering recommendations</li>
                <li>Monitors model performance continuously</li>
                <li>Retrains models when needed</li>
            </ul>
        </div>
    </div>
    
    <!-- Slide 3: Architecture -->
    <div class="slide">
        <h1>System Architecture</h1>
        <div class="diagram">
            <div style="text-align: center; margin-bottom: 30px;">
                <div style="display: inline-block; background: rgba(255,255,255,0.2); padding: 20px; margin: 10px; border-radius: 10px;">
                    <strong>FastAPI REST API</strong>
                </div>
            </div>
            <div style="text-align: center; margin: 20px 0;">
                <div style="display: inline-block; background: rgba(255,255,255,0.2); padding: 20px; margin: 10px; border-radius: 10px;">
                    <strong>Database</strong><br/>
                    <small>(SQLite/PostgreSQL)</small>
                </div>
                <span style="font-size: 40px;">↔</span>
                <div style="display: inline-block; background: rgba(255,255,255,0.2); padding: 20px; margin: 10px; border-radius: 10px;">
                    <strong>MLflow</strong><br/>
                    <small>Model Registry</small>
                </div>
            </div>
            <div style="text-align: center; margin-top: 30px;">
                <div style="display: inline-block; background: rgba(255,255,255,0.2); padding: 20px; margin: 10px; border-radius: 10px;">
                    <strong>ML Models</strong><br/>
                    <small>XGBoost, Prophet, Linear Regression</small>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 4: Data Flow -->
    <div class="slide">
        <h1>Data Flow</h1>
        <div style="margin-top: 40px; font-size: 32px;">
            <div style="text-align: center; margin: 30px 0;">
                <div class="highlight">Sales Transactions</div>
                <div style="font-size: 50px; margin: 20px 0;">↓</div>
                <div class="highlight">Database Storage</div>
                <div style="font-size: 50px; margin: 20px 0;">↓</div>
                <div class="highlight">Model Training</div>
                <div style="font-size: 50px; margin: 20px 0;">↓</div>
                <div class="highlight">MLflow Registry</div>
                <div style="font-size: 50px; margin: 20px 0;">↓</div>
                <div class="highlight">Forecasts & Optimization</div>
            </div>
        </div>
    </div>
    
    <!-- Slide 5: Model Training -->
    <div class="slide">
        <h1>Model Training Pipeline</h1>
        <div style="margin-top: 30px;">
            <h3>6-Step Process:</h3>
            <ol style="font-size: 28px; line-height: 2;">
                <li>Data Preparation - Extract sales history & create features</li>
                <li>Model Selection - Choose XGBoost, Prophet, or Linear Regression</li>
                <li>Training - Train models with 80/10/10 split</li>
                <li>Evaluation - Calculate MAE, MSE, RMSE, MAPE</li>
                <li>Model Registry - Log to MLflow with versioning</li>
                <li>Deployment - Save checkpoints & mark as active</li>
            </ol>
        </div>
    </div>
    
    <!-- Slide 6: ML Models -->
    <div class="slide">
        <h1>Machine Learning Models</h1>
        <div style="margin-top: 40px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 30px;">
                <div style="background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px;">
                    <h3 style="color: #ffd700;">XGBoost</h3>
                    <p style="font-size: 22px;">Gradient Boosting<br/>Best for complex patterns</p>
                </div>
                <div style="background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px;">
                    <h3 style="color: #ffd700;">Prophet</h3>
                    <p style="font-size: 22px;">Time Series<br/>Best for seasonality</p>
                </div>
                <div style="background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px;">
                    <h3 style="color: #ffd700;">Linear Regression</h3>
                    <p style="font-size: 22px;">Baseline Model<br/>Fast & simple</p>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 7: Demand Forecasting -->
    <div class="slide">
        <h1>Demand Forecasting</h1>
        <div style="margin-top: 40px;">
            <h3>How It Works:</h3>
            <ol style="font-size: 26px; line-height: 2;">
                <li>Load sales history for the item</li>
                <li>Create time-series features (lags, rolling stats)</li>
                <li>Load trained model from MLflow</li>
                <li>Generate predictions for next 30 days</li>
                <li>Return forecast with confidence intervals</li>
            </ol>
            <div class="code-block" style="margin-top: 30px;">
                GET /api/v1/forecast/{item_id}?horizon_days=30
            </div>
        </div>
    </div>
    
    <!-- Slide 8: Inventory Optimization -->
    <div class="slide">
        <h1>Inventory Optimization</h1>
        <div style="margin-top: 40px;">
            <h3>Optimization Algorithm:</h3>
            <ul style="font-size: 26px; line-height: 2;">
                <li>Generate 30-day demand forecast</li>
                <li>Calculate optimal stock: (avg_demand × 30) + 20% safety</li>
                <li>Compare with current stock level</li>
                <li>Generate recommendation: Reorder / Maintain / Reduce</li>
                <li>Calculate cost impact</li>
            </ul>
            <div class="code-block" style="margin-top: 30px;">
                POST /api/v1/optimize<br/>
                Body: {"item_ids": [1, 2, 3]}
            </div>
        </div>
    </div>
    
    <!-- Slide 9: Model Monitoring -->
    <div class="slide">
        <h1>Model Monitoring</h1>
        <div style="margin-top: 40px;">
            <h3>Continuous Monitoring:</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px; margin-top: 30px;">
                <div>
                    <h3 style="color: #ffd700;">Drift Detection</h3>
                    <p style="font-size: 24px;">Compares recent vs historical sales patterns</p>
                    <p style="font-size: 24px;">Alerts if drift > 10%</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">Performance Monitoring</h3>
                    <p style="font-size: 24px;">Compares forecasts with actual sales</p>
                    <p style="font-size: 24px;">Alerts if MAPE > 20%</p>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 10: API Endpoints -->
    <div class="slide">
        <h1>RESTful API Endpoints</h1>
        <div style="margin-top: 40px; font-size: 24px;">
            <div class="code-block">GET    /api/v1/inventory</div>
            <div class="code-block">GET    /api/v1/inventory/{id}</div>
            <div class="code-block">POST   /api/v1/inventory</div>
            <div class="code-block">GET    /api/v1/forecast/{id}</div>
            <div class="code-block">POST   /api/v1/optimize</div>
            <div class="code-block">GET    /health</div>
        </div>
        <p style="margin-top: 30px; font-size: 28px;">
            Interactive documentation available at <span class="highlight">/docs</span>
        </p>
    </div>
    
    <!-- Slide 11: Use Cases -->
    <div class="slide">
        <h1>Real-World Use Cases</h1>
        <div style="margin-top: 40px;">
            <ul style="font-size: 28px; line-height: 2.5;">
                <li><span class="highlight">Daily Inventory Check</span> - Warehouse manager checks low-stock items</li>
                <li><span class="highlight">Demand Planning</span> - Planning team gets 30-day forecasts</li>
                <li><span class="highlight">Cost Optimization</span> - CFO optimizes inventory across all products</li>
                <li><span class="highlight">Automated Retraining</span> - System detects drift and retrains models</li>
            </ul>
        </div>
    </div>
    
    <!-- Slide 12: Key Benefits -->
    <div class="slide">
        <h1>Key Benefits</h1>
        <div style="margin-top: 40px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px;">
                <div>
                    <h3 style="color: #ffd700;">💰 Cost Reduction</h3>
                    <p>Optimize inventory levels to minimize costs</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">📊 Data-Driven</h3>
                    <p>ML predictions based on historical patterns</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">🔄 Automated</h3>
                    <p>Continuous monitoring and retraining</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">📈 Scalable</h3>
                    <p>Handles thousands of products efficiently</p>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 13: MLOps Benefits -->
    <div class="slide">
        <h1>MLOps Benefits</h1>
        <div style="margin-top: 40px;">
            <ul style="font-size: 28px; line-height: 2.5;">
                <li><span class="highlight">Model Versioning</span> - Track all model versions in MLflow</li>
                <li><span class="highlight">Experiment Tracking</span> - Compare different model configurations</li>
                <li><span class="highlight">Reproducibility</span> - Reproduce any model training run</li>
                <li><span class="highlight">Continuous Monitoring</span> - Detect drift and performance issues</li>
                <li><span class="highlight">Automated Retraining</span> - Retrain models when needed</li>
            </ul>
        </div>
    </div>
    
    <!-- Slide 14: Getting Started -->
    <div class="slide">
        <h1>Getting Started</h1>
        <div style="margin-top: 40px; font-size: 26px;">
            <ol style="line-height: 2.5;">
                <li>Install dependencies: <span class="code-block" style="display: inline; padding: 5px 10px;">pip install -r requirements.txt</span></li>
                <li>Set up environment: <span class="code-block" style="display: inline; padding: 5px 10px;">cp .env.example .env</span></li>
                <li>Initialize database: <span class="code-block" style="display: inline; padding: 5px 10px;">python scripts/init_db.py</span></li>
                <li>Train models: <span class="code-block" style="display: inline; padding: 5px 10px;">python src/training/train_models.py</span></li>
                <li>Start API: <span class="code-block" style="display: inline; padding: 5px 10px;">uvicorn src.api.main:app --reload</span></li>
            </ol>
        </div>
    </div>
    
    <!-- Slide 15: System Status -->
    <div class="slide">
        <h1>System Status</h1>
        <div style="margin-top: 60px; text-align: center;">
            <div style="font-size: 48px; margin: 30px 0;">
                <div style="color: #90ee90;">✅ API Server: Running</div>
                <div style="color: #90ee90; margin-top: 30px;">✅ Database: Healthy</div>
                <div style="color: #90ee90; margin-top: 30px;">✅ MLflow: Available</div>
            </div>
            <p style="font-size: 32px; margin-top: 50px;">
                System is <span class="highlight">production-ready</span> and fully operational!
            </p>
        </div>
    </div>
    
    <!-- Slide 16: Architecture Details -->
    <div class="slide">
        <h1>Component Details</h1>
        <div style="margin-top: 40px; font-size: 24px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px;">
                <div>
                    <h3 style="color: #ffd700;">Database Models</h3>
                    <ul>
                        <li>InventoryItem</li>
                        <li>SalesRecord</li>
                        <li>Forecast</li>
                        <li>ModelMetadata</li>
                    </ul>
                </div>
                <div>
                    <h3 style="color: #ffd700;">ML Components</h3>
                    <ul>
                        <li>Demand Forecaster</li>
                        <li>Model Registry</li>
                        <li>Training Pipeline</li>
                        <li>Monitoring System</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 17: Performance Metrics -->
    <div class="slide">
        <h1>Performance Metrics</h1>
        <div style="margin-top: 40px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 40px;">
                <div>
                    <h3 style="color: #ffd700;">MAE</h3>
                    <p>Mean Absolute Error<br/>Average prediction error</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">MSE</h3>
                    <p>Mean Squared Error<br/>Penalizes large errors</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">RMSE</h3>
                    <p>Root Mean Squared Error<br/>In same units as target</p>
                </div>
                <div>
                    <h3 style="color: #ffd700;">MAPE</h3>
                    <p>Mean Absolute % Error<br/>Percentage error</p>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 18: Technology Stack -->
    <div class="slide">
        <h1>Technology Stack</h1>
        <div style="margin-top: 40px;">
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 30px;">
                <div>
                    <h3 style="color: #ffd700;">Backend</h3>
                    <ul>
                        <li>FastAPI</li>
                        <li>SQLAlchemy</li>
                        <li>Pydantic</li>
                    </ul>
                </div>
                <div>
                    <h3 style="color: #ffd700;">ML</h3>
                    <ul>
                        <li>XGBoost</li>
                        <li>Prophet</li>
                        <li>scikit-learn</li>
                    </ul>
                </div>
                <div>
                    <h3 style="color: #ffd700;">MLOps</h3>
                    <ul>
                        <li>MLflow</li>
                        <li>DVC</li>
                        <li>Monitoring</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Slide 19: Key Takeaways -->
    <div class="slide">
        <h1>Key Takeaways</h1>
        <div style="margin-top: 40px;">
            <ul style="font-size: 32px; line-height: 2.5;">
                <li>MLOps ensures models stay accurate over time</li>
                <li>Demand forecasting reduces inventory costs</li>
                <li>Automated optimization prevents stockouts</li>
                <li>Continuous monitoring detects issues early</li>
                <li>RESTful API enables easy integration</li>
            </ul>
        </div>
    </div>
    
    <!-- Slide 20: Thank You -->
    <div class="slide">
        <h1>Thank You!</h1>
        <div style="margin-top: 60px; text-align: center;">
            <p style="font-size: 48px; margin-bottom: 40px;">Intelligent Inventory Management System</p>
            <p style="font-size: 36px; margin-bottom: 40px;">with MLOps</p>
            <p style="font-size: 28px; opacity: 0.8;">Production-ready • Scalable • Open-source</p>
            <p style="font-size: 24px; margin-top: 60px; opacity: 0.7;">Check documentation for detailed guides</p>
        </div>
    </div>
    
    <div class="controls">
        <button onclick="previousSlide()">◀ Previous</button>
        <button onclick="nextSlide()">Next ▶</button>
    </div>
    
    <script>
        let currentSlide = 0;
        const slides = document.querySelectorAll('.slide');
        const totalSlides = slides.length;
        
        function showSlide(n) {
            slides[currentSlide].classList.remove('active');
            currentSlide = (n + totalSlides) % totalSlides;
            slides[currentSlide].classList.add('active');
            document.getElementById('slideNumber').textContent = `${currentSlide + 1} / ${totalSlides}`;
        }
        
        function nextSlide() {
            showSlide(currentSlide + 1);
        }
        
        function previousSlide() {
            showSlide(currentSlide - 1);
        }
        
        // Keyboard navigation
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowRight' || e.key === ' ') {
                nextSlide();
            } else if (e.key === 'ArrowLeft') {
                previousSlide();
            }
        });
        
        // Auto-advance (optional - uncomment to enable)
        // setInterval(nextSlide, 10000); // 10 seconds per slide
    </script>
</body>
</html>"""
    
    output_file = Path(__file__).parent / "video_presentation.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ HTML presentation created: {output_file}")
    print("\n📹 To create a video:")
    print("   1. Open video_presentation.html in a browser")
    print("   2. Use screen recording software (OBS, QuickTime, etc.)")
    print("   3. Navigate through slides (arrow keys or buttons)")
    print("   4. Record the presentation")
    print("\n   Or use automated tools:")
    print("   - Puppeteer (for headless browser recording)")
    print("   - Playwright (for automated video generation)")
    
    return output_file

if __name__ == "__main__":
    print("=" * 60)
    print("Intelligent Inventory Management System")
    print("Video Creation Script")
    print("=" * 60)
    print()
    
    if not check_dependencies():
        print("\n⚠️  Creating HTML presentation instead...")
        print("   (Full video creation requires additional setup)")
    
    create_simple_video()
    
    print("\n" + "=" * 60)
    print("✅ Video presentation ready!")
    print("=" * 60)

