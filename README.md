# Turn2MD

将 DeepSeek、ChatGPT 等网页中的聊天内容转换成 Markdown，并尽量无损保留原始 LaTeX 公式。

- **当前版本**：`2.0.0`
- **发布者**：`witchbeing`

## Windows 安装版（推荐）

直接双击运行安装包 `release\Turn2MD-Setup-2.0.0.exe`：

1. 安装启动时可自由选择**仅为当前用户安装**（免管理员权限，默认装至 `%LOCALAPPDATA%\Programs\Turn2MD`）或**为所有用户安装**（默认装至 `C:\Program Files\Turn2MD`）。
2. 支持自定义安装目录、开始菜单快捷方式、桌面快捷方式、覆盖升级以及 Windows「应用和功能」标准卸载。
3. 安装后无需配置 Python，启动秒开。

### 桌面版功能亮点（v2.0.0）

- **现代极简卡片界面（PySide6 / Qt6）**：高分屏清晰渲染，支持**跟随系统 / 浅色 / 深色**主题一键切换，自动同步 Windows 10/11 原生深浅标题栏。
- **窗口置顶**：点击顶栏「置顶」按钮即可保持小窗悬浮，边看网页边转换。
- **统计徽章**：转换后直观展示来源格式（`网页 HTML` / `纯文本`）、公式数量与字符数。
- **可折叠 Markdown 预览区**：默认紧凑折叠，点击「展开预览」平滑展开；支持直接微调内容、**重新复制**回剪贴板以及**另存为 `.md` 文件**（`Ctrl + S`）。
- **快捷操作**：`Ctrl + Enter` 随时触发转换，转换结果自动写回剪贴板。

## 自行重新构建安装程序

修改源代码后，双击 `build_installer.bat`（或 `build_exe.bat`）即可一键完成以下流程：

1. 安装 Python 构建依赖（`requirements-build.txt`）
2. 检查/生成品牌图标与安装向导素材（`scripts/generate_icon.py`）
3. 运行单元测试（`tests/`）
4. 使用 PyInstaller 按 `Turn2MD.spec` 打包应用目录至 `dist\Turn2MD\`
5. 使用 Inno Setup 6 按 `installer\Turn2MD.iss` 编译产出 `release\Turn2MD-Setup-2.0.0.exe`

> 如果仅需构建应用目录而不打安装包，可运行：`build_installer.bat --app-only`。
> 构建安装程序需提前安装 Python 3.10+ 与 [Inno Setup 6](https://jrsoftware.org/isdl.php)（可通过 `winget install --id JRSoftware.InnoSetup --scope user` 安装）。

## 原理解释

网页渲染公式时，肉眼看到的是 KaTeX/MathJax 生成的 HTML。普通的“复制为纯文本”经常会丢掉公式定界符或结构。本工具优先读取 Windows 剪贴板中的 HTML，从 KaTeX/MathJax 隐藏节点提取原始 TeX，再输出 `$...$` 或 `$$...$$`。

## 源码运行与命令行用法

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

启动桌面界面：

```powershell
python turn2md_gui.pyw
```

命令行转换剪贴板并写回：

```powershell
python chat_to_md.py
```

读取 HTML 文件并输出 Markdown：

```powershell
python chat_to_md.py -i copied.html -o result.md --format html
```

从管道读取并打印结果：

```powershell
Get-Content copied.txt -Raw | python chat_to_md.py --format text --stdout
```

纯文本模式会把 `\(...\)`、`\[...\]` 分别转换为 `$...$`、`$$...$$`。如果网页复制时已经彻底丢失了 LaTeX 源码，纯文本无法无损反推，因此建议直接从浏览器复制后立刻运行本工具。
