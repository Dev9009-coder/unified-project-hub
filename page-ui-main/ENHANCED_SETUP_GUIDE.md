# 🚀 Prompt2Flutter Enhanced - Setup Guide

## ✨ New Features Added

### Two-Step AI Workflow:
1. **Gemini AI Analysis** → Breaks down your app idea into structured features
2. **User Confirmation** → Review, select, and modify features
3. **Grok AI Generation** → Generates error-free Flutter code based on selected features

### Key Improvements:
- 🧠 **Smart Feature Analysis**: Gemini analyzes your idea and categorizes features (Core, Advanced, Optional)
- ✅ **Feature Selection**: Pick exactly what you want in your app
- 📝 **Prompt Optimization**: Gemini creates a detailed, production-ready prompt for Grok
- 🎯 **Better Accuracy**: More structured input = better Flutter code output
- 🛡️ **Error Prevention**: Clear requirements reduce generation errors

---

## 📋 Prerequisites

Same as before, plus:

### New Requirement: **Gemini API Key**
- Visit: https://makersuite.google.com/app/apikey
- Create a new API key (free tier available)
- Keep it ready for setup

---

## 🚀 Installation & Setup

### Step 1: Install Dependencies

```powershell
# Navigate to your project
cd c:\Users\Dell\Downloads\page-ui-main\page-ui-main

# Install new dependencies
pip install -r prompt2flutter_requirements.txt
```

### Step 2: Set API Keys

**You need BOTH API keys now:**

**PowerShell:**
```powershell
# Set Gemini API Key
$env:GEMINI_API_KEY="your-gemini-api-key-here"

# Set Groq API Key (existing)
$env:GROQ_API_KEY="your-groq-api-key-here"
```

**Command Prompt:**
```cmd
set GEMINI_API_KEY=your-gemini-api-key-here
set GROQ_API_KEY=your-groq-api-key-here
```

**Permanent Setup (Windows):**
1. Search "Environment Variables" in Windows
2. Click "New" under User variables
3. Add both:
   - Variable name: `GEMINI_API_KEY` → Your Gemini key
   - Variable name: `GROQ_API_KEY` → Your Groq key

### Step 3: Verify Setup

```powershell
# Check if keys are set
echo $env:GEMINI_API_KEY
echo $env:GROQ_API_KEY
```

### Step 4: Run the Application

```powershell
python prompt2flutter_app.py
```

You should see:
```
============================================================
🚀 Prompt2Flutter - Flutter App Generator
============================================================
✨ Generate complete Flutter apps from text prompts!
🤖 Powered by Groq AI
============================================================

📋 Prerequisites:
  ✓ Flutter SDK installed
  ✓ Android SDK configured
  ✓ Java JDK installed
  ✓ GROQ_API_KEY environment variable set

🌐 Server starting on http://localhost:5002
============================================================
```

### Step 5: Access the Enhanced Interface

Open browser:
```
http://localhost:5002
```

**Bonus:** Classic version still available at:
```
http://localhost:5002/classic
```

---

## 📖 How to Use the Enhanced Version

### **STEP 1: Describe Your App**

You can provide either:

**Option A - One Line:**
```
A fitness tracking app with workout logging
```

**Option B - Detailed Description:**
```
Create a comprehensive fitness tracker where users can:
- Log daily workouts with exercises, sets, reps, and weight
- Track meals and calories with a food database
- View progress charts and statistics
- Set fitness goals and get reminders
- Beautiful Material 3 UI with animations
```

Both work! Gemini will analyze and expand it.

### **STEP 2: Review Features**

Gemini will return:
- **App Summary**: Clear 2-3 sentence explanation
- **Core Features** (4-6): Essential functionality (pre-selected)
- **Advanced Features** (3-5): Enhances UX significantly (pre-selected)
- **Optional Features** (2-3): Nice-to-have (not selected by default)

**You can:**
- ✅ Keep pre-selected features
- ❌ Uncheck features you don't want
- ✅ Select optional features you want

### **STEP 3: Generate App**

Click "Confirm & Generate App"

The system will:
1. **Optimize Prompt** with Gemini (creates detailed requirements)
2. **Generate Code** with Grok (creates Flutter files)
3. **Build APK** automatically (2-5 minutes)

Then download:
- 📦 **Source Code ZIP** - Full Flutter project
- 📱 **APK** - Ready to install on Android

---

## 🎯 Example Workflow

### Input (Step 1):
```
Category: Finance
Idea: A budget tracker with expense categories
```

### Gemini Analysis (Step 2):
```json
{
  "app_name": "Smart Budget Tracker",
  "app_summary": "A comprehensive budget management app...",
  "core_features": [
    {
      "title": "Add Expense Entry",
      "user_perspective": "User can quickly add expense with amount, category, date",
      "technical_perspective": "Form with TextFormField, DatePicker, Category dropdown, SQLite storage"
    },
    ...
  ],
  "advanced_features": [...],
  "optional_features": [...]
}
```

### Selected Features → Optimized Prompt (Step 3):
```
Create a budget tracking Flutter application with the following requirements:

App Overview:
A comprehensive budget management app that helps users track daily expenses...

Core Functionality:
1. Expense Entry Management
   - Users must be able to add new expenses with the following fields:
     * Amount (double, required, min: 0.01)
     * Category (dropdown: Food, Transport, Shopping, Bills, Other)
     * Date (DatePicker, defaults to today)
     * Description (optional text, max 200 chars)
     * Payment method (Cash, Card, UPI)
   
   - Implementation Requirements:
     * Use TextFormField with proper validation
     * Show error messages for invalid inputs
     * Save to SQLite database immediately
     * Show success SnackBar after saving
     * Clear form after successful save

2. View Expense List
   ...

Technical Requirements:
- Database: SQLite with sqflite package
- Table Schema:
  CREATE TABLE expenses (
    id INTEGER PRIMARY KEY,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT,
    payment_method TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
  )
...
```

This detailed prompt → **Better Flutter code** from Grok!

---

## 🔧 Troubleshooting

### Issue: "GEMINI_API_KEY not set"
**Solution:** Set the environment variable as shown in Step 2.

### Issue: Gemini returns invalid JSON
**Solution:** The client has automatic JSON extraction and error handling. If this persists, check your API key validity.

### Issue: Feature analysis too generic
**Solution:** Provide more details in your input. Instead of "a todo app", write "a todo app with categories, priorities, due dates, and reminders".

### Issue: Want to skip Gemini analysis
**Solution:** Use the classic version at `http://localhost:5002/classic`

---

## 🆚 Enhanced vs Classic Comparison

| Feature | Classic | Enhanced |
|---------|---------|----------|
| Input | Direct prompt | One-line or detailed |
| Feature Planning | Manual | AI-assisted breakdown |
| Feature Selection | N/A | Interactive selection |
| Prompt Quality | User-dependent | AI-optimized |
| Error Prevention | Low | High |
| User Control | Low | High |
| Workflow | 1-step | 3-step |

---

## 📊 API Endpoints

### New Endpoints:

**1. Analyze App Idea**
```http
POST /api/analyze_idea
Content-Type: application/json

{
  "user_input": "A fitness tracker app",
  "category": "Health & Fitness"
}

Response:
{
  "status": "success",
  "app_name": "fitness_tracker",
  "app_summary": "...",
  "core_features": [...],
  "advanced_features": [...],
  "optional_features": [...]
}
```

**2. Optimize Prompt**
```http
POST /api/optimize_prompt
Content-Type: application/json

{
  "app_name": "fitness_tracker",
  "app_summary": "...",
  "selected_features": [...]
}

Response:
{
  "status": "success",
  "optimized_prompt": "Detailed prompt for Grok..."
}
```

### Existing Endpoints:
- `POST /api/generate` - Generate Flutter code
- `POST /api/build_apk/<id>` - Build APK
- `GET /api/download_zip/<id>` - Download source
- `GET /api/download_apk/<id>` - Download APK

---

## 🎨 Architecture

```
User Input (One-line/Detailed)
         ↓
    Gemini API
         ↓
Feature Breakdown (Core/Advanced/Optional)
         ↓
User Selection & Confirmation
         ↓
    Gemini API
         ↓
Optimized Detailed Prompt
         ↓
     Grok API
         ↓
Flutter Code Generation
         ↓
File Writing + Flutter Build
         ↓
APK + Source Code Ready
```

---

## 📁 New Files Added

```
prompt2flutter_enhanced/
├── gemini_client.py                    # NEW: Gemini API integration
├── prompt2flutter_app.py               # UPDATED: New routes added
├── prompt2flutter_requirements.txt     # UPDATED: google-generativeai added
├── templates/
│   ├── prompt2flutter_enhanced.html    # NEW: Enhanced UI
│   └── prompt2flutter.html             # Existing: Classic UI
└── static/
    ├── prompt2flutter_enhanced.js      # NEW: Enhanced workflow JS
    └── prompt2flutter.js               # Existing: Classic JS
```

---

## 🔐 Security Notes

- ⚠️ **Never commit API keys** to version control
- 🔒 Use `.env` files for production
- 🛡️ Both APIs have rate limits - monitor usage
- 🔐 Gemini free tier: 60 requests/minute
- 🔐 Groq free tier: Varies by plan

---

## 💡 Tips for Best Results

### For Gemini Analysis:
1. **Be specific**: "Expense tracker with categories and charts" > "Money app"
2. **Mention key features**: "With offline storage and export to CSV"
3. **Target audience**: "For small business owners" or "For students"
4. **UI preferences**: "Modern Material 3 UI with animations"

### Feature Selection:
1. **Start small**: Select only core features for first version
2. **Test first**: Generate → Test → Add more features later
3. **Core features**: Always keep these selected (app won't work without them)
4. **Optional features**: Can be added in v2

---

## 🤝 Support

For issues:
1. Check this guide first
2. Verify API keys are set correctly
3. Check `flutter doctor` output
4. Review error logs in the UI
5. Try classic version to isolate Gemini issues

---

## 🌟 Credits

- **Gemini AI** (Google) - Feature analysis & prompt optimization
- **Groq AI** - Flutter code generation (LLaMA 3.3 70B)
- **Flutter SDK** - Cross-platform framework
- **Python Flask** - Web framework

---

**Version:** 2.0.0 Enhanced
**Built with ❤️ by the community**
