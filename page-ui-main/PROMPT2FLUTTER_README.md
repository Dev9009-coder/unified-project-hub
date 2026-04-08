# 🚀 Prompt2Flutter

Generate complete Flutter applications from text prompts using Groq AI. Automatically builds APKs and provides web previews.

![Prompt2Flutter](https://img.shields.io/badge/AI-Groq%20Powered-purple)
![Flutter](https://img.shields.io/badge/Flutter-Latest-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)

## ✨ Features

- 🤖 **AI-Powered Generation**: Uses Groq's LLaMA 3.3 70B model to generate production-ready Flutter code
- 📱 **Automatic APK Building**: Builds Android APK automatically after code generation
- 🌐 **Web Preview**: Generates Flutter web build for instant preview in browser
- 💾 **SQLite Database**: Full CRUD operations with local persistence
- 🎨 **Material 3 UI**: Modern, colorful interfaces with proper navigation
- 📦 **Source Code Export**: Download complete project as ZIP
- 🔄 **Real-time Build Logs**: Watch the build process in real-time

## 📋 Prerequisites

Before running Prompt2Flutter, ensure you have the following installed:

### 1. **Flutter SDK**
```bash
# Windows: Download from https://docs.flutter.dev/get-started/install/windows
# Verify installation:
flutter doctor
```

### 2. **Android SDK**
- Install Android Studio or Android SDK Command-line Tools
- Configure Android SDK path in environment variables
- Accept Android licenses:
```bash
flutter doctor --android-licenses
```

### 3. **Java JDK**
```bash
# Download JDK 11 or later
# Verify:
java -version
```

### 4. **Python 3.8+**
```bash
python --version
```

### 5. **Groq API Key**
- Sign up at https://console.groq.com
- Generate an API key
- Keep it handy for setup

## 🚀 Installation & Setup

### Step 1: Clone/Download the Project

```bash
cd path/to/prompt2flutter
```

### Step 2: Create Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate venv
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r prompt2flutter_requirements.txt
```

### Step 4: Set Groq API Key

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="your-groq-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set GROQ_API_KEY=your-groq-api-key-here
```

**Linux/Mac:**
```bash
export GROQ_API_KEY="your-groq-api-key-here"
```

**Permanent Setup (Windows):**
1. Search for "Environment Variables" in Windows
2. Click "New" under User variables
3. Variable name: `GROQ_API_KEY`
4. Variable value: Your API key
5. Click OK

### Step 5: Verify Flutter Configuration

```bash
flutter doctor -v
```

Ensure all Flutter checks pass, especially:
- ✅ Flutter SDK
- ✅ Android toolchain
- ✅ Android Studio or VS Code

## 🎯 Running the Application

### Start the Server

```bash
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

### Access the Web Interface

Open your browser and navigate to:
```
http://localhost:5002
```

## 📖 Usage Guide

### 1. **Describe Your App**

Select a category from the dropdown:
- 💰 Salary Tracker
- 📦 Inventory Manager
- 📊 Attendance System
- 🧾 Billing/Invoice
- 📝 Notes/Todo
- 💳 Budget Planner
- 👥 Contact Manager
- 🎨 Custom App

### 2. **Write Detailed Prompt**

Example prompt:
```
Create a salary tracker app with:
- Add/edit salary entries with date, amount, description
- Monthly salary filter and statistics
- Total salary summary with charts
- SQLite database for offline storage
- Beautiful Material 3 UI with vibrant colors
- Bottom navigation with Home and Stats screens
```

### 3. **Generate + Build**

Click the **"Generate + Build APK"** button. The system will:

1. ✅ Send prompt to Groq AI (~10-30 seconds)
2. ✅ Generate Flutter code with all files
3. ✅ Write files to disk
4. ✅ Run `flutter pub get` (~20-40 seconds)
5. ✅ Build APK `flutter build apk --release` (~2-5 minutes)
6. ✅ Build web preview (~1-2 minutes)

**Total Time: ~3-7 minutes**

### 4. **Download & Preview**

Once complete, you can:
- 👁️ **Preview UI**: Opens web preview in new tab
- 📦 **Download Source ZIP**: Get complete Flutter project
- 📱 **Download APK**: Download installable Android APK

## 📁 Project Structure

```
prompt2flutter/
├── prompt2flutter_app.py          # Main Flask application
├── groq_flutter_client.py         # Groq AI integration
├── flutter_builder.py             # Flutter build automation
├── prompt2flutter_db.py           # SQLite database
├── prompt2flutter_requirements.txt # Python dependencies
├── templates/
│   └── prompt2flutter.html        # Web interface
├── static/
│   ├── prompt2flutter.css         # Styles
│   └── prompt2flutter.js          # Frontend logic
├── generated_apps/                # Generated Flutter projects
│   └── <id>/
│       └── <project_name>/
│           ├── lib/
│           ├── pubspec.yaml
│           └── build/
└── prompt2flutter.db              # SQLite database
```

## 🔧 API Endpoints

### Generate & Build
```http
POST /api/generate_build
Content-Type: application/json

{
  "prompt": "Create a todo app with...",
  "category": "Notes"
}
```

**Response:**
```json
{
  "status": "success",
  "id": 1,
  "project_name": "todo_app",
  "preview_url": "/preview/1/",
  "zip_url": "/api/download_zip/1",
  "apk_url": "/api/download_apk/1",
  "apk_ready": true,
  "web_ready": true
}
```

### Download Source ZIP
```http
GET /api/download_zip/<id>
```

### Download APK
```http
GET /api/download_apk/<id>
```

### Web Preview
```http
GET /preview/<id>/
```

### Generation History
```http
GET /api/history
```

## 🛠️ Troubleshooting

### Issue: "GROQ_API_KEY not set"
**Solution:** Set the environment variable as described in Step 4 of setup.

### Issue: "Flutter command not found"
**Solution:** 
1. Verify Flutter is installed: `flutter --version`
2. Add Flutter to PATH: `C:\path\to\flutter\bin`
3. Restart terminal/IDE

### Issue: "Android licenses not accepted"
**Solution:**
```bash
flutter doctor --android-licenses
```
Accept all licenses.

### Issue: APK build fails
**Solution:**
1. Run `flutter doctor -v` to check configuration
2. Ensure Android SDK is properly installed
3. Check Java JDK version (11+)
4. Try building a test Flutter app manually:
```bash
flutter create test_app
cd test_app
flutter build apk
```

### Issue: Web preview not working
**Solution:**
- Ensure Flutter web support is enabled:
```bash
flutter channel stable
flutter upgrade
flutter config --enable-web
```

## 🎨 Example Prompts

### Salary Tracker
```
Create a salary tracker with monthly view, add/edit/delete salary entries, 
total calculations, bar charts, and export to CSV. Use teal and blue colors.
```

### Inventory Manager
```
Build an inventory management app with product CRUD, barcode scanner, 
low stock alerts, category filtering, and search. Modern orange theme.
```

### Attendance System
```
Create an attendance tracker with check-in/out, monthly calendar view, 
late arrival detection, export reports, and statistics dashboard.
```

## 🔐 Security Notes

- ⚠️ **Never commit API keys to version control**
- 🔒 **Use environment variables for sensitive data**
- 🛡️ **Validate user input on both frontend and backend**
- 🔐 **Implement rate limiting in production**

## 📊 Performance

- **Code Generation**: 10-30 seconds
- **APK Build**: 2-5 minutes (first build slower)
- **Web Build**: 1-2 minutes
- **Total**: 3-7 minutes per app

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - feel free to use in personal and commercial projects.

## 🌟 Credits

- **Groq AI** - LLaMA 3.3 70B model for code generation
- **Flutter** - Cross-platform framework
- **Flask** - Python web framework

## 📞 Support

For issues and questions:
- Check troubleshooting section above
- Review build logs in the UI
- Verify all prerequisites are installed
- Check Flutter doctor output

---

**Built with ❤️ using Flutter, Groq AI, and Python Flask**

**Version:** 1.0.0
