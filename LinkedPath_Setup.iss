; Optional Inno Setup script for LinkedPath_Setup.exe (Windows 10/11 64-bit)
; Compile with Inno Setup Compiler (iscc LinkedPath_Setup.iss) after running build_windows.bat

[Setup]
AppName=LINK PATH — The Interactive Linked List Builder
AppVersion=1.0.0
AppPublisher=Class 12 CS Interactive Lab
DefaultDirName={autopf}\LinkedPath
DefaultGroupName=LINK PATH
OutputDir=dist
OutputBaseFilename=LinkedPath_Setup
SetupIconFile=assets\icons\app_icon.ico
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\LinkedPath.exe

[Tasks]
Name: "desktopicon"; Description: "Create a &Desktop shortcut"; GroupDescription: "Additional icons:"

[Files]
Source: "dist\LinkedPath_Portable\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\LINK PATH"; Filename: "{app}\LinkedPath.exe"
Name: "{group}\Uninstall LINK PATH"; Filename: "{uninstallexe}"
Name: "{autodesktop}\LINK PATH"; Filename: "{app}\LinkedPath.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LinkedPath.exe"; Description: "Launch LINK PATH"; Flags: nowait postinstall skipifsilent
