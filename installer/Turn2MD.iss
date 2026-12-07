; Turn2MD Windows 安装程序脚本（Inno Setup 6）

#define MyAppName "Turn2MD"
#define MyAppVersion "2.0.0"
#define MyAppPublisher "witchbeing"
#define MyAppExeName "Turn2MD.exe"
#define MyAppDescription "网页公式与聊天内容一键转 Markdown 工具"

[Setup]
AppId={{8F5E3B9A-6C1D-4E2B-9A44-7B8F2C1E2000}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppComments={#MyAppDescription}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes

; 允许用户在安装启动时自由选择：仅为当前用户安装（免 UAC）或为所有用户安装（Program Files）
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

; 64 位现代 Windows 环境
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; 高压缩率与输出位置
OutputDir=..\release
OutputBaseFilename=Turn2MD-Setup-{#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes

; 视觉样式与专属品牌素材
WizardStyle=modern
SetupIconFile=..\assets\turn2md.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName} {#MyAppVersion}
WizardImageFile=..\assets\wizard_banner.bmp
WizardSmallImageFile=..\assets\wizard_small.bmp
WizardImageStretch=no

; 版本元信息
VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Windows 安装程序
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

; 覆盖安装与升级时自动提示关闭正在运行的实例
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "chinesesimplified"; MessagesFile: "ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\Turn2MD\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyAppDescription}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyAppDescription}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
