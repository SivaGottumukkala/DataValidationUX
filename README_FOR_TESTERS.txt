================================================================================
DATA VALIDATION UX - QUICK START GUIDE
================================================================================

Welcome! This is a 4-step installation (takes 10-15 minutes).

================================================================================
STEP 1: Install Python 3.11+
================================================================================

1. Open folder: installers\
2. Double-click: python-3.11.9-amd64.exe
3. IMPORTANT: Check the box "Add Python to PATH" !!
4. Click "Install Now"
5. Wait 2 minutes

Verify:
- Open Command Prompt (search "cmd" in Windows)
- Type: python --version
- Should show: Python 3.11.x

If not found: You forgot to check "Add Python to PATH". Uninstall and reinstall.

================================================================================
STEP 2: Install Node.js 20.x
================================================================================

1. In installers\ folder
2. Double-click: node-v20.11.0-x64.msi
3. Click "Next" through the wizard
4. Wait 2 minutes

Verify:
- Open NEW Command Prompt (close old one first!)
- Type: node --version
- Should show: v20.x.x

================================================================================
STEP 3: Run Automated Setup
================================================================================

1. In the main folder (where this README is)
2. Double-click: SETUP.bat
3. Wait 5-8 minutes (it installs everything automatically)
4. You'll see:
   [1/7] Checking Python... OK
   [2/7] Checking Node.js... OK
   [3/7] Upgrading pip... OK
   [4/7] Installing Python packages... (wait 2 min)
   [5/7] Installing Node.js packages... (wait 3 min)
   [6/7] Initializing database... OK
   [7/7] Running tests... OK

   Installation Complete!

================================================================================
STEP 4: Start Application
================================================================================

1. Double-click: START.bat
2. Wait 30-60 seconds
3. Two black windows will open (keep them open!)
4. Your browser will open to: http://localhost:3000
5. You'll see the Data Validation dashboard

IMPORTANT: Keep the two black windows open while using the app!

================================================================================
USING THE APPLICATION
================================================================================

Quick Test:
1. Click "Excel Single" in the menu
2. Upload a source Excel file
3. Upload a target Excel file
4. Click "Start Validation"
5. View results and download report

For detailed instructions, see: docs\USER_GUIDE.md

================================================================================
WHEN YOU'RE DONE
================================================================================

Double-click: STOP.bat
(This closes the servers and black windows)

================================================================================
IF SOMETHING GOES WRONG
================================================================================

Problem: Python not found
Fix: Reinstall Python and check "Add Python to PATH"

Problem: Node not found
Fix: Restart computer, then open NEW Command Prompt

Problem: SETUP.bat fails
Fix: Double-click REINSTALL.bat

Problem: Application won't start
Fix: Run STOP.bat, then START.bat again

For more help, see: docs\TROUBLESHOOTING.md

================================================================================
SYSTEM REQUIREMENTS
================================================================================

- Windows 10/11 (64-bit)
- 4 GB RAM (8 GB recommended)
- 2 GB free disk space
- Internet connection (for initial setup only)

================================================================================
DOCUMENTATION
================================================================================

Quick reference:       docs\QUICK_REFERENCE.md (1 page)
Complete guide:        docs\INSTALL_GUIDE.md
User manual:           docs\USER_GUIDE.md
Troubleshooting:       docs\TROUBLESHOOTING.md

================================================================================
FEEDBACK
================================================================================

Please test:
- Single file validation
- Batch validation
- Viewing results
- Downloading reports
- History page

Report any issues you find!

================================================================================
THAT'S IT! Follow the 4 steps above and you're ready to go.
================================================================================
