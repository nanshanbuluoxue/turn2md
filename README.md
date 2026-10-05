# turn2md

将 DeepSeek、ChatGPT 等网页中的聊天内容转换成 Markdown，并尽量保留原始 LaTeX 公式。

## Windows 桌面版

直接打开 `dist\Turn2MD.exe`，先在网页中复制聊天内容，然后点击“转换剪贴板为 Markdown”。转换结果会覆盖回剪贴板，可以立即粘贴到 Markdown 编辑器中。桌面版也支持 `Ctrl+Enter` 快捷键。

如需自己重新生成 EXE，双击 `build_exe.bat` 即可。生成结果位于 `dist\Turn2MD.exe`；构建过程需要联网安装 Python 依赖，生成后的 EXE 可以独立运行，不要求目标电脑安装 Python。

> 注意：日常使用只需打开 `dist\Turn2MD.exe`，不要打开 `build_exe.bat`。后者仅供修改源代码后重新打包使用，因此构建电脑必须已经安装 Python。

网页渲染公式时，肉眼看到的是 KaTeX/MathJax 生成的 HTML。普通的“复制为纯文本”经常会丢掉公式定界符或结构。本工具优先读取 Windows 剪贴板中的 HTML，从 KaTeX/MathJax 隐藏节点提取原始 TeX，再输出 `$...$` 或 `$$...$$`。

## 安装

```powershell
python -m pip install -r requirements.txt
```

## 最简单的用法

1. 在网页中选中并复制聊天内容（`Ctrl+C`）。
2. 在本目录运行：

   ```powershell
   python chat_to_md.py
   ```

3. 转换后的 Markdown 已经写回剪贴板，直接粘贴到 `.md` 文件即可。

## 其他用法

读取 HTML 文件并输出 Markdown：

```powershell
python chat_to_md.py -i copied.html -o result.md --format html
```

从管道读取并打印结果：

```powershell
Get-Content copied.txt -Raw | python chat_to_md.py --format text --stdout
```

纯文本模式会把 `\(...\)`、`\[...\]` 分别转换为 `$...$`、`$$...$$`。如果网页复制时已经彻底丢失了 LaTeX 源码，纯文本无法无损反推，因此建议直接从浏览器复制后立刻运行本工具。
