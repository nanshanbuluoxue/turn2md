; *** Inno Setup 6.5+ 简体中文语言文件 ***

[LangOptions]
LanguageName=简体中文
LanguageID=$0804
LanguageCodePage=936
DialogFontName=Microsoft YaHei UI
DialogFontSize=9
WelcomeFontName=Microsoft YaHei UI
WelcomeFontSize=13

[Messages]
; *** 应用程序标题
SetupAppTitle=安装
SetupWindowTitle=安装 - %1
UninstallAppTitle=卸载
UninstallAppFullTitle=卸载 %1

; *** 常规提示
InformationTitle=提示
ConfirmTitle=确认
ErrorTitle=错误

; *** 启动消息
SetupLdrStartupMessage=即将安装 %1，是否继续？
LdrCannotCreateTemp=无法创建临时文件，安装已中止
LdrCannotExecTemp=无法在临时目录中执行文件，安装已中止
HelpTextNote=

; *** 启动错误
LastErrorMessage=%1。%n%n错误 %2：%3
SetupFileMissing=安装目录中缺少文件 %1。请修复该问题或重新获取安装程序。
SetupFileCorrupt=安装文件已损坏，请重新获取安装程序。
SetupFileCorruptOrWrongVer=安装文件已损坏，或与当前安装程序版本不兼容。
InvalidParameter=命令行包含无效参数：%n%n%1
SetupAlreadyRunning=安装程序已在运行中。
WindowsVersionNotSupported=此程序不支持您当前的 Windows 版本。
WindowsServicePackRequired=此程序需要 %1 Service Pack %2 或更高版本。
NotOnThisPlatform=此程序无法在 %1 上运行。
OnlyOnThisPlatform=此程序必须在 %1 上运行。
OnlyOnTheseArchitectures=此程序仅支持以下处理器架构的 Windows 系统：%n%n%1
WinVersionTooLowError=此程序需要 %1 %2 或更高版本。
WinVersionTooHighError=此程序不能在 %1 %2 或更高版本上安装。
AdminPrivilegesRequired=安装此程序需要以管理员身份登录。
PowerUserPrivilegesRequired=安装此程序需要管理员或 Power Users 权限。
SetupAppRunningError=安装程序检测到 %1 正在运行。%n%n请先关闭所有正在运行的实例，然后点击“确定”继续，或点击“取消”退出。
UninstallAppRunningError=卸载程序检测到 %1 正在运行。%n%n请先关闭所有正在运行的实例，然后点击“确定”继续，或点击“取消”退出。

; *** 安装权限模式选择
PrivilegesRequiredOverrideTitle=选择安装模式
PrivilegesRequiredOverrideInstruction=请选择安装模式
PrivilegesRequiredOverrideText1=您可以为所有用户安装 %1（需要管理员权限），或仅为当前用户安装。
PrivilegesRequiredOverrideText2=您可以仅为当前用户安装 %1，或为所有用户安装（需要管理员权限）。
PrivilegesRequiredOverrideAllUsers=为所有用户安装(&A)
PrivilegesRequiredOverrideAllUsersRecommended=为所有用户安装（推荐）(&A)
PrivilegesRequiredOverrideCurrentUser=仅为我安装(&M)
PrivilegesRequiredOverrideCurrentUserRecommended=仅为我安装（免管理员权限，推荐）(&M)

; *** 目录错误
ErrorCreatingDir=安装程序无法创建目录“%1”
ErrorTooManyFilesInDir=无法在目录“%1”中创建文件，该目录中的文件数量过多

; *** 安装通用提示
ExitSetupTitle=退出安装
ExitSetupMessage=安装尚未完成。如果现在退出，程序将不会被安装。%n%n您可以稍后再次运行安装程序完成安装。%n%n确定要退出安装吗？
AboutSetupMenuItem=关于安装程序(&A)...
AboutSetupTitle=关于安装程序
AboutSetupMessage=%1 版本 %2%n%3%n%n%1 主页：%n%4
AboutSetupNote=
TranslatorNote=

; *** 按钮
ButtonBack=< 上一步(&B)
ButtonNext=下一步(&N) >
ButtonInstall=安装(&I)
ButtonOK=确定
ButtonCancel=取消
ButtonYes=是(&Y)
ButtonYesToAll=全部是(&A)
ButtonNo=否(&N)
ButtonNoToAll=全部否(&O)
ButtonFinish=完成(&F)
ButtonBrowse=浏览(&B)...
ButtonWizardBrowse=浏览(&R)...
ButtonNewFolder=新建文件夹(&M)

; *** 选择语言
SelectLanguageTitle=选择安装语言
SelectLanguageLabel=请选择安装过程中使用的语言。

; *** 向导通用文本
ClickNext=点击“下一步”继续，或点击“取消”退出安装程序。
BeveledLabel=Turn2MD 安装向导
BrowseDialogTitle=浏览文件夹
BrowseDialogLabel=请在下方列表中选择一个文件夹，然后点击“确定”。
NewFolderName=新建文件夹

; *** 欢迎页
WelcomeLabel1=欢迎使用 [name] 安装向导
WelcomeLabel2=此向导将在您的电脑上安装 [name/ver]。%n%n建议您在继续之前关闭其他正在运行的应用程序。

; *** 选择目标位置
WizardSelectDir=选择目标位置
SelectDirDesc=您想将 [name] 安装到哪里？
SelectDirLabel3=安装程序将把 [name] 安装到以下文件夹中。
SelectDirBrowseLabel=点击“下一步”继续。如需选择其他文件夹，请点击“浏览”。
DiskSpaceGBLabel=至少需要 [gb] GB 的可用磁盘空间。
DiskSpaceMBLabel=至少需要 [mb] MB 的可用磁盘空间。
CannotInstallToNetworkDrive=无法安装到网络驱动器。
CannotInstallToUNCPath=无法安装到 UNC 网络路径。
InvalidPath=请输入包含盘符的完整路径，例如：%n%nC:\APP
InvalidDrive=您选择的驱动器或共享路径不存在或无法访问，请重新选择。
DiskSpaceWarningTitle=磁盘空间不足
DiskSpaceWarning=安装至少需要 %1 KB 可用空间，但所选驱动器仅剩余 %2 KB。%n%n是否仍要继续？
DirNameTooLong=文件夹名称或路径过长。
InvalidDirName=文件夹名称无效。
BadDirName32=文件夹名称不能包含以下任何字符：%n%n%1
DirExistsTitle=文件夹已存在
DirExists=文件夹：%n%n%1%n%n已经存在。是否仍要安装到此文件夹？
DirDoesntExistTitle=文件夹不存在
DirDoesntExist=文件夹：%n%n%1%n%n不存在。是否立即创建？

; *** 选择附加任务
WizardSelectTasks=选择附加任务
SelectTasksDesc=您想要执行哪些附加任务？
SelectTasksLabel2=请选择在安装 [name] 时希望执行的附加任务，然后点击“下一步”。

; *** 选择开始菜单文件夹
WizardSelectProgramGroup=选择开始菜单文件夹
SelectStartMenuFolderDesc=您想将程序的快捷方式放在哪里？
SelectStartMenuFolderLabel3=安装程序将在以下开始菜单文件夹中创建快捷方式。
SelectStartMenuFolderBrowseLabel=点击“下一步”继续。如需更改文件夹，请点击“浏览”。
MustEnterGroupName=必须输入文件夹名称。
GroupNameTooLong=文件夹名称或路径过长。
InvalidGroupName=文件夹名称无效。
BadGroupName=文件夹名称不能包含以下任何字符：%n%n%1
NoProgramGroupCheck2=不创建开始菜单文件夹(&D)

; *** 准备安装
WizardReady=准备安装
ReadyLabel1=安装程序现已准备好在您的电脑上安装 [name]。
ReadyLabel2a=点击“安装”开始安装，或点击“上一步”查看和修改设置。
ReadyLabel2b=点击“安装”开始安装。
ReadyMemoUserInfo=用户信息：
ReadyMemoDir=目标位置：
ReadyMemoType=安装类型：
ReadyMemoComponents=选定组件：
ReadyMemoGroup=开始菜单文件夹：
ReadyMemoTasks=附加任务：

; *** 准备安装（检测运行中程序）
WizardPreparing=正在准备安装
PreparingDesc=安装程序正在准备将 [name] 安装到您的电脑上。
PreviousInstallNotCompleted=之前某个程序的安装或卸载尚未完成，需要重启电脑后继续。%n%n重启后请再次运行安装程序以完成 [name] 的安装。
CannotContinue=无法继续安装，请点击“取消”退出。
ApplicationsFound=以下应用程序正在使用需要更新的文件，建议允许安装程序自动关闭它们。
ApplicationsFound2=以下应用程序正在使用需要更新的文件，建议允许安装程序自动关闭它们，安装完成后将尝试重新启动。
CloseApplications=自动关闭这些应用程序(&A)
DontCloseApplications=不关闭这些应用程序(&D)
ErrorCloseApplications=安装程序未能自动关闭所有相关应用程序，建议手动关闭后再继续。
PrepareToInstallNeedsRestart=需要重启电脑后才能继续安装 [name]。%n%n是否立即重启？

; *** 正在安装
WizardInstalling=正在安装
InstallingLabel=请稍候，安装程序正在您的电脑上安装 [name]。

; *** 安装完成
FinishedHeadingLabel=[name] 安装向导已完成
FinishedLabelNoIcons=安装程序已在您的电脑上完成了 [name] 的安装。
FinishedLabel=安装程序已在您的电脑上完成了 [name] 的安装。您可以通过桌面或开始菜单快捷方式启动本程序。
ClickFinish=点击“完成”退出安装向导。
FinishedRestartLabel=需要重启电脑以完成 [name] 的安装，是否立即重启？
FinishedRestartMessage=需要重启电脑以完成 [name] 的安装。%n%n是否立即重启？
ShowReadmeCheck=查看自述文件
YesRadio=是，立即重启电脑(&Y)
NoRadio=否，稍后手动重启(&N)
RunEntryExec=立即运行 %1
RunEntryShellExec=查看 %1

; *** 安装过程状态
SetupAborted=安装未完成。%n%n请解决问题后重新运行安装程序。
AbortRetryIgnoreSelectAction=选择操作
AbortRetryIgnoreRetry=重试(&T)
AbortRetryIgnoreIgnore=忽略错误并继续(&I)
AbortRetryIgnoreCancel=取消安装
RetryCancelSelectAction=选择操作
RetryCancelRetry=重试(&T)
RetryCancelCancel=取消
StatusClosingApplications=正在关闭应用程序...
StatusCreateDirs=正在创建目录...
StatusExtractFiles=正在释放程序文件...
StatusDownloadFiles=正在下载文件...
StatusCreateIcons=正在创建快捷方式...
StatusCreateIniEntries=正在写入配置项...
StatusCreateRegistryEntries=正在写入注册表项...
StatusRegisterFiles=正在注册文件...
StatusSavingUninstall=正在保存卸载信息...
StatusRunProgram=正在完成安装...
StatusRestartingApplications=正在重启应用程序...
StatusRollback=正在回滚更改...

; *** 卸载显示后缀
UninstallDisplayNameMark=%1 (%2)
UninstallDisplayNameMarks=%1 (%2, %3)
UninstallDisplayNameMark32Bit=32 位
UninstallDisplayNameMark64Bit=64 位
UninstallDisplayNameMarkAllUsers=所有用户
UninstallDisplayNameMarkCurrentUser=当前用户

; *** 卸载消息
UninstallNotFound=文件“%1”不存在，无法卸载。
UninstallOpenError=无法打开文件“%1”，无法卸载
UninstallUnsupportedVer=当前卸载程序无法识别卸载日志“%1”的格式，无法卸载
UninstallUnknownEntry=卸载日志中遇到未知条目（%1）
ConfirmUninstall=确定要从您的电脑上彻底卸载 %1 及其所有组件吗？
UninstallOnlyOnWin64=此安装只能在 64 位 Windows 上卸载。
OnlyAdminCanUninstall=只有管理员权限用户才能卸载此程序。
UninstallStatusLabel=请稍候，正在从您的电脑上移除 %1。
UninstalledAll=已成功从您的电脑上卸载 %1。
UninstalledMost=%1 卸载完成。%n%n部分文件未能自动移除，您可以手动删除。
UninstalledAndNeedsRestart=需要重启电脑以完成 %1 的卸载。%n%n是否立即重启？
UninstallDataCorrupted=文件“%1”已损坏，无法卸载
WizardUninstalling=正在卸载
StatusUninstalling=正在卸载 %1...
ShutdownBlockReasonInstallingApp=正在安装 %1。
ShutdownBlockReasonUninstallingApp=正在卸载 %1。

[CustomMessages]
NameAndVersion=%1 %2
AdditionalIcons=快捷方式：
CreateDesktopIcon=创建桌面快捷方式(&D)
CreateQuickLaunchIcon=创建快速启动快捷方式(&Q)
ProgramOnTheWeb=%1 主页
UninstallProgram=卸载 %1
LaunchProgram=启动 %1
AssocFileExtension=将 %1 与 %2 文件关联(&A)
AssocingFileExtension=正在将 %1 与 %2 文件关联...
AutoStartProgramGroupDescription=开机启动：
AutoStartProgram=开机自动启动 %1
AddonHostProgramNotFound=在所选目录中未找到 %1。%n%n是否仍要继续？
