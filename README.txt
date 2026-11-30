========================================================================
LINK PATH — THE INTERACTIVE LINKED LIST BUILDER
Class 12 Computer Science Desktop Educational Game (PySide6 / Python 3.11)
========================================================================

1. OVERVIEW
-----------
LINK PATH is a completely offline desktop educational game where students
construct Singly, Doubly, Circular Singly, and Circular Doubly Linked Lists
by dragging nodes, selecting pointer tools, connecting real object references,
and validating complete paths.

Key Features:
- Real pointer-based Python Linked List engine (SinglyNode, DoublyNode, HEAD, NULL)
- Immediate component compatibility validation with animated bounce-back rejection
- 4 Core Challenges + 5 Game Modes (Build, Mystery, Repair, Traversal, Random)
- Progressive Hint system + 100-point rubric + Achievement Badges
- Classroom Mode (Individual, 2, 3, or 4 Teams with Live Scoreboard)
- Offline visual assets (custom illustrations, icons, badges) and WAV sound effects
  (sound is muted by default; toggle in Settings; F11 for Full-Screen)

2. QUICK START ON WINDOWS 10 / 11 (64-BIT)
------------------------------------------
A) Build Standalone Windows Executable (One-Click):
   1. Extract LinkedPath_Source.zip.
   2. Double-click `build_windows.bat`.
   3. The script creates a virtual environment, installs PySide6 & PyInstaller,
      runs all automated unit tests, and outputs:
      - dist\LinkedPath_Portable\LinkedPath.exe
      - dist\LinkedPath_Windows.zip
      - dist\LinkedPath_Setup.exe (automatically if Inno Setup is installed)

B) Run Directly from Source:
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python main.py

C) Run Automated Unit Tests:
   python -m unittest discover -s tests -v
