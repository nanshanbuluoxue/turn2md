#!/usr/bin/env python3
"""将网页聊天内容转换为尽量保留 LaTeX 公式的 Markdown。

在 Windows 上不带参数运行时，程序读取剪贴板中的 HTML（优先）或纯文本，
转换后把 Markdown 写回剪贴板。也可以从 HTML/文本文件或标准输入读取。
"""

from __future__ import annotations

import argparse
import ctypes
import html
import re
import sys
import time
from ctypes import wintypes
from pathlib import Path
from typing import Final


MATH_TOKEN_PREFIX: Final = "TURN2MDMATH"


class ClipboardError(RuntimeError):
    """剪贴板操作失败。"""


def _windows_api():
    """返回带有 64 位安全签名的 Win32 剪贴板 API。"""
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]
    user32.RegisterClipboardFormatW.restype = wintypes.UINT
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalSize.restype = ctypes.c_size_t
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.restype = wintypes.HGLOBAL
    return user32, kernel32


def _open_windows_clipboard(user32, attempts: int = 10) -> None:
    """短暂重试，避免浏览器刚复制完成时仍占用剪贴板。"""
    for _ in range(attempts):
        if user32.OpenClipboard(None):
            return
        time.sleep(0.05)
    raise ClipboardError("无法打开剪贴板，请稍后重试")


def _windows_clipboard_html() -> str | None:
    """读取 Windows 的 CF_HTML，并正确处理以字节计数的偏移量。"""
    if sys.platform != "win32":
        return None

    user32, kernel32 = _windows_api()
    fmt = user32.RegisterClipboardFormatW("HTML Format")
    _open_windows_clipboard(user32)
    try:
        handle = user32.GetClipboardData(fmt)
        if not handle:
            return None
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            return None
        try:
            size = kernel32.GlobalSize(handle)
            raw = ctypes.string_at(pointer, size).rstrip(b"\x00")
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()

    # CF_HTML 的 StartHTML/EndHTML 是原始 UTF-8 字节偏移，不能对解码后的字符串切片。
    header = raw[: min(len(raw), 4096)].decode("ascii", errors="ignore")
    start_match = re.search(r"StartHTML:\s*(\d+)", header, re.I)
    end_match = re.search(r"EndHTML:\s*(\d+)", header, re.I)
    if start_match and end_match:
        start, end = int(start_match.group(1)), int(end_match.group(1))
        if 0 <= start < end <= len(raw):
            raw = raw[start:end]
    else:
        marker_start = raw.find(b"<!--StartFragment-->")
        marker_end = raw.find(b"<!--EndFragment-->")
        if marker_start >= 0 and marker_end > marker_start:
            raw = raw[marker_start + len(b"<!--StartFragment-->") : marker_end]
    return raw.decode("utf-8", errors="replace")


def _windows_clipboard_text() -> str:
    if sys.platform != "win32":
        raise ClipboardError("自动读取剪贴板目前仅支持 Windows，请改用 --input 或管道输入")
    user32, kernel32 = _windows_api()
    _open_windows_clipboard(user32)
    try:
        handle = user32.GetClipboardData(13)  # CF_UNICODETEXT
        if not handle:
            return ""
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            return ""
        try:
            return ctypes.wstring_at(pointer)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def _set_windows_clipboard_text(text: str) -> None:
    if sys.platform != "win32":
        raise ClipboardError("自动写入剪贴板目前仅支持 Windows，请改用 --output")
    user32, kernel32 = _windows_api()
    movable = 0x0002
    raw = (text + "\0").encode("utf-16-le")
    handle = kernel32.GlobalAlloc(movable, len(raw))
    if not handle:
        raise ClipboardError("无法分配剪贴板内存")
    pointer = kernel32.GlobalLock(handle)
    if not pointer:
        kernel32.GlobalFree(handle)
        raise ClipboardError("无法锁定剪贴板内存")
    ctypes.memmove(pointer, raw, len(raw))
    kernel32.GlobalUnlock(handle)
    try:
        _open_windows_clipboard(user32)
    except ClipboardError:
        kernel32.GlobalFree(handle)
        raise
    try:
        user32.EmptyClipboard()
        if not user32.SetClipboardData(13, handle):
            kernel32.GlobalFree(handle)
            raise ClipboardError("无法写入剪贴板")
        handle = None  # 成功后内存所有权交给系统
    finally:
        user32.CloseClipboard()


def normalize_tex(tex: str) -> str:
    """清理从 HTML 属性/注释节点取出的 TeX。"""
    tex = html.unescape(tex)
    tex = tex.replace("\u00a0", " ").replace("\u200b", "").replace("\ufeff", "")
    tex = tex.strip()
    # annotation 中有时仍包含原始定界符，避免生成双层定界符。
    pairs = (("\\[", "\\]"), ("\\(", "\\)"), ("$$", "$$"), ("$", "$"))
    for left, right in pairs:
        if tex.startswith(left) and tex.endswith(right) and len(tex) >= len(left) + len(right):
            tex = tex[len(left) : -len(right)].strip()
            break
    return tex


def _math_markdown(tex: str, display: bool) -> str:
    tex = normalize_tex(tex)
    return f"\n\n$$\n{tex}\n$$\n\n" if display else f"${tex}$"


def html_to_markdown(source: str) -> str:
    """从网页 HTML 提取 KaTeX/MathJax 源码并转换成 Markdown。"""
    try:
        from bs4 import BeautifulSoup, NavigableString
        from markdownify import markdownify
    except ImportError as exc:
        raise RuntimeError("缺少依赖，请先运行：pip install -r requirements.txt") from exc

    soup = BeautifulSoup(source, "html.parser")
    saved_math: dict[str, str] = {}

    def save_math(tex: str, display: bool) -> str:
        token = f"{MATH_TOKEN_PREFIX}{len(saved_math):06d}END"
        saved_math[token] = _math_markdown(tex, display)
        return token

    # KaTeX 公式的可访问性 MathML 中保留着最可靠的原始 TeX。
    for katex in list(soup.select(".katex")):
        annotation = katex.select_one('annotation[encoding="application/x-tex" i]')
        if not annotation:
            continue
        display_wrapper = katex.find_parent(class_="katex-display")
        target = display_wrapper or katex
        target.replace_with(NavigableString(save_math(annotation.get_text(), bool(display_wrapper))))

    # MathJax 3 通常也提供 application/x-tex annotation。
    for container in list(soup.select("mjx-container")):
        annotation = container.select_one('annotation[encoding="application/x-tex" i]')
        if annotation:
            display = container.get("display") == "true" or "MathJax_Display" in container.get("class", [])
            container.replace_with(NavigableString(save_math(annotation.get_text(), display)))

    # MathJax 2 把源码放在 type="math/tex[; mode=display]" 的 script 中。
    for script in list(soup.find_all("script", attrs={"type": re.compile(r"^math/tex", re.I)})):
        script_type = script.get("type", "")
        previous = script.find_previous_sibling()
        if previous and any(str(c).lower().startswith("mathjax") for c in previous.get("class", [])):
            previous.decompose()
        script.replace_with(NavigableString(save_math(script.get_text(), "mode=display" in script_type.lower())))

    # 页面交互控件和不可见内容不应进入笔记。
    for node in list(soup.select("style, script, svg, button, noscript, template")):
        node.decompose()

    markdown = markdownify(
        str(soup),
        heading_style="ATX",
        bullets="-",
        strong_em_symbol="*",
        escape_asterisks=False,
        escape_underscores=False,
    )
    for token, formula in saved_math.items():
        markdown = markdown.replace(token, formula)
    return clean_markdown(markdown)


def repair_plain_text(text: str) -> str:
    """修复纯文本里仍可识别的公式定界符。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ").replace("\u200b", "").replace("\ufeff", "")
    # DeepSeek/ChatGPT 的纯文本复制常用 \(...\) 和 \[...\]，不少 MD 渲染器只认 $。
    text = re.sub(r"\\\[\s*(.*?)\s*\\\]", lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text, flags=re.S)
    text = re.sub(r"\\\(\s*(.*?)\s*\\\)", lambda m: f"${m.group(1).strip()}$", text, flags=re.S)
    return clean_markdown(text)


def clean_markdown(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip() + "\n"


def convert(source: str, input_format: str = "auto") -> str:
    if input_format == "html" or (
        input_format == "auto"
        and bool(re.search(r"</?[a-z][a-z0-9:-]*(?:\s+[^<>]*?)?/?>", source, re.I))
    ):
        return html_to_markdown(source)
    return repair_plain_text(source)


def convert_windows_clipboard() -> tuple[str, bool]:
    """转换当前剪贴板并写回，返回（转换结果，是否使用了 HTML）。"""
    clipboard_html = _windows_clipboard_html()
    used_html = bool(clipboard_html)
    source = clipboard_html if clipboard_html else _windows_clipboard_text()
    if not source:
        raise ClipboardError("剪贴板中没有可转换的文字")
    result = convert(source, "html" if used_html else "text")
    _set_windows_clipboard_text(result)
    return result, used_html


def write_windows_clipboard(text: str) -> None:
    """将指定 Markdown 文本写入 Windows 剪贴板。"""
    _set_windows_clipboard_text(text)


def count_markdown_formulas(text: str) -> tuple[int, int]:
    """统计 Markdown 文本中的（块级公式数, 行内公式数）。"""
    display_count = len(re.findall(r"(?m)^\$\$\s*$", text)) // 2
    without_display_marks = re.sub(r"(?m)^\$\$\s*$", "", text)
    inline_count = len(re.findall(r"(?<!\\)(?<!\$)\$(?!\$)", without_display_marks)) // 2
    return display_count, inline_count


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="把网页聊天记录转换为保留 LaTeX 公式的 Markdown")
    parser.add_argument("-i", "--input", type=Path, help="输入 HTML/文本文件；省略则读取剪贴板")
    parser.add_argument("-o", "--output", type=Path, help="输出 .md 文件；省略则写回剪贴板")
    parser.add_argument("--format", choices=("auto", "html", "text"), default="auto", help="输入格式（默认自动判断）")
    parser.add_argument("--stdout", action="store_true", help="将结果打印到标准输出")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.input:
            source = args.input.read_text(encoding="utf-8")
            detected_format = args.format
        elif not sys.stdin.isatty():
            source = sys.stdin.read()
            detected_format = args.format
        else:
            clipboard_html = _windows_clipboard_html()
            source = clipboard_html if clipboard_html else _windows_clipboard_text()
            detected_format = "html" if clipboard_html and args.format == "auto" else args.format

        result = convert(source, detected_format)
        if args.output:
            args.output.write_text(result, encoding="utf-8")
            print(f"已写入：{args.output}", file=sys.stderr)
        elif args.stdout:
            sys.stdout.write(result)
        else:
            _set_windows_clipboard_text(result)
            print("转换完成，Markdown 已写回剪贴板。", file=sys.stderr)
        return 0
    except (OSError, RuntimeError, ClipboardError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
