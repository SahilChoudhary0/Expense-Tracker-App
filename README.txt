EXPENSE TRACKER ANDROID APP SOURCE

This ZIP contains:
- main.py: Kivy graphical Android app source.
- buildozer.spec: configuration for building an APK.

IMPORTANT: This is source code, NOT a compiled APK.
Pydroid 3 can run the original Python console program, but APK compilation
normally requires a Linux computer or Linux cloud environment with Buildozer.

Build steps in Linux:
1. Install Buildozer and its Android build dependencies.
2. Open this folder in the terminal.
3. Run: buildozer android debug
4. Find the generated APK in the bin/ folder.

The app includes Add, View, Total, Search and Delete features using SQLite.
