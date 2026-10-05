"""Turn2MD Windows 桌面程序。"""

from __future__ import annotations

import ctypes
import re
import tkinter as tk
from tkinter import messagebox, ttk

from chat_to_md import ClipboardError, convert_windows_clipboard


APP_NAME = "Turn2MD"


class Turn2MDApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title(APP_NAME)
        root.geometry("520x330")
        root.minsize(480, 300)
        root.configure(bg="#f5f7fb")

        style = ttk.Style(root)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 20, "bold"), background="#f5f7fb")
        style.configure("Text.TLabel", font=("Microsoft YaHei UI", 10), background="#f5f7fb", foreground="#4b5563")
        style.configure("Status.TLabel", font=("Microsoft YaHei UI", 10), background="#eef2ff", foreground="#3730a3")
        style.configure("Convert.TButton", font=("Microsoft YaHei UI", 12, "bold"), padding=(20, 13))

        frame = ttk.Frame(root, padding=(34, 28, 34, 24), style="TFrame")
        frame.pack(fill="both", expand=True)
        style.configure("TFrame", background="#f5f7fb")

        ttk.Label(frame, text="Turn2MD", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            frame,
            text="复制 DeepSeek、ChatGPT 等网页中的聊天内容，\n然后点击按钮，即可修复公式并转换为 Markdown。",
            style="Text.TLabel",
            justify="left",
        ).pack(anchor="w", pady=(8, 22))

        self.button = ttk.Button(
            frame,
            text="转换剪贴板为 Markdown",
            style="Convert.TButton",
            command=self.convert_clipboard,
            cursor="hand2",
        )
        self.button.pack(fill="x")

        self.status = tk.StringVar(value="等待转换：请先在网页中按 Ctrl+C 复制内容")
        ttk.Label(
            frame,
            textvariable=self.status,
            style="Status.TLabel",
            anchor="center",
            padding=(12, 12),
        ).pack(fill="x", pady=(18, 0))

        ttk.Label(frame, text="快捷键：Ctrl + Enter", style="Text.TLabel").pack(anchor="center", pady=(12, 0))
        root.bind("<Control-Return>", lambda _event: self.convert_clipboard())

    def convert_clipboard(self) -> None:
        self.button.state(["disabled"])
        self.status.set("正在读取和转换剪贴板……")
        self.root.update_idletasks()
        try:
            result, used_html = convert_windows_clipboard()
            display_count = len(re.findall(r"(?m)^\$\$\s*$", result)) // 2
            without_display_marks = re.sub(r"(?m)^\$\$\s*$", "", result)
            inline_count = len(re.findall(r"(?<!\\)(?<!\$)\$(?!\$)", without_display_marks)) // 2
            formula_count = display_count + inline_count
            source_label = "网页 HTML" if used_html else "纯文本"
            self.status.set(f"转换成功！已写回剪贴板（{source_label}，约 {formula_count} 个公式）")
        except (ClipboardError, OSError, RuntimeError) as exc:
            self.status.set("转换失败，请检查剪贴板内容后重试")
            messagebox.showerror(APP_NAME, str(exc), parent=self.root)
        except Exception as exc:  # GUI 中兜底显示异常，避免无控制台时静默退出。
            self.status.set("转换失败")
            messagebox.showerror(APP_NAME, f"发生未预期错误：\n{exc}", parent=self.root)
        finally:
            self.button.state(["!disabled"])


def main() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    root = tk.Tk()
    Turn2MDApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
