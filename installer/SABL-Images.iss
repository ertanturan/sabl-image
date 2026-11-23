#define AppName "Simple Images"
#define AppVersion "0.1.0"

[Setup]
AppId={{0B44AA71-4EA2-49A4-9EAA-B820F196A385}
AppName={#AppName}
AppVersion={#AppVersion}
ChangesAssociations=yes
DefaultDirName={autopf}\Simple Images
DefaultGroupName=Simple Images
OutputDir=..\dist\installer
OutputBaseFilename=Simple-Images-Setup-v{#AppVersion}-x64
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayName=Simple Images

[Files]
Source: "..\dist\Simple Images\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Simple Images"; Filename: "{app}\Simple Images.exe"
Name: "{autodesktop}\Simple Images"; Filename: "{app}\Simple Images.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Registry]
Root: HKCU; Subkey: "Software\Classes\SABL.Images"; ValueType: string; ValueData: "Simple Images"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\SABL.Images\DefaultIcon"; ValueType: string; ValueData: "{app}\Simple Images.exe,0"
Root: HKCU; Subkey: "Software\Classes\SABL.Images\shell\open\command"; ValueType: string; ValueData: """{app}\Simple Images.exe"" ""%1"""
Root: HKCU; Subkey: "Software\SABL Images\Capabilities"; ValueType: string; ValueName: "ApplicationName"; ValueData: "Simple Images"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\SABL Images\Capabilities"; ValueType: string; ValueName: "ApplicationDescription"; ValueData: "Offline image viewer"
Root: HKCU; Subkey: "Software\RegisteredApplications"; ValueType: string; ValueName: "Simple Images"; ValueData: "Software\SABL Images\Capabilities"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Classes\Applications\Simple Images.exe\shell\open\command"; ValueType: string; ValueData: """{app}\Simple Images.exe"" ""%1"""; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\.png\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".png"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jpg\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jpg"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jpeg\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jpeg"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jpe\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jpe"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.bmp\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".bmp"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.gif\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".gif"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.webp\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".webp"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.tif\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".tif"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.tiff\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".tiff"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.ico\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".ico"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.icns\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".icns"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jfif\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jfif"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.avif\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".avif"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.heic\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".heic"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.heif\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".heif"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jxl\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jxl"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.jp2\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".jp2"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.j2k\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".j2k"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.dds\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".dds"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.tga\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".tga"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.psd\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".psd"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.pcx\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pcx"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.ppm\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".ppm"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.pgm\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pgm"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.pbm\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pbm"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.pnm\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pnm"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.svg\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".svg"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.svgz\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".svgz"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.dng\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".dng"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.cr2\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".cr2"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.cr3\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".cr3"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.nef\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".nef"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.arw\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".arw"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.raf\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".raf"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.rw2\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".rw2"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.orf\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".orf"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.pef\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".pef"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.srw\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".srw"; ValueData: "SABL.Images"
Root: HKCU; Subkey: "Software\Classes\.raw\OpenWithProgids"; ValueType: string; ValueName: "SABL.Images"; ValueData: ""; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\SABL Images\Capabilities\FileAssociations"; ValueType: string; ValueName: ".raw"; ValueData: "SABL.Images"

[Run]
Filename: "{app}\Simple Images.exe"; Description: "Open Simple Images"; Flags: postinstall nowait skipifsilent
