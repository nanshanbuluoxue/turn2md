"""Turn2MD Windows 桌面程序（PySide6 现代极简界面）。"""

from __future__ import annotations

import ctypes
import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QParallelAnimationGroup,
    QPropertyAnimation,
    QSettings,
    Qt,
    QTimer,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QIcon,
    QKeySequence,
    QPixmap,
    QShortcut,
)
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from chat_to_md import (
    ClipboardError,
    convert_windows_clipboard,
    count_markdown_formulas,
    write_windows_clipboard,
)

APP_NAME = "Turn2MD"
APP_VERSION = "2.0.0"
APP_PUBLISHER = "witchbeing"
APP_USER_MODEL_ID = f"{APP_PUBLISHER}.{APP_NAME}.{APP_VERSION}"

THEME_SYSTEM = "system"
THEME_LIGHT = "light"
THEME_DARK = "dark"
THEME_CYCLE = (THEME_SYSTEM, THEME_LIGHT, THEME_DARK)

PREVIEW_EXPANDED_HEIGHT = 250


def resource_path(relative_path: str) -> Path:
    """兼容源码运行与 PyInstaller 打包后的资源定位。"""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        candidate = base / relative_path
        if candidate.exists():
            return candidate
        return Path(sys.executable).parent / relative_path
    return Path(__file__).resolve().parent / relative_path


def detect_windows_dark_mode() -> bool:
    """检测系统当前是否为深色主题。"""
    app = QApplication.instance()
    if app is not None:
        scheme = app.styleHints().colorScheme()
        if scheme == Qt.ColorScheme.Dark:
            return True
        if scheme == Qt.ColorScheme.Light:
            return False

    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            ) as key:
                value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return int(value) == 0
        except OSError:
            pass
    return False


def apply_windows_titlebar_theme(hwnd: int, dark: bool) -> None:
    """同步 Windows 10/11 原生窗口标题栏深浅色。"""
    if sys.platform != "win32" or not hwnd:
        return
    try:
        dwmapi = ctypes.windll.dwmapi
        value = ctypes.c_int(1 if dark else 0)
        # Windows 11 / Windows 10 2004+ 使用属性 20，旧版 Win10 回退属性 19
        res = dwmapi.DwmSetWindowAttribute(
            ctypes.c_void_p(hwnd), 20, ctypes.byref(value), ctypes.sizeof(value)
        )
        if res != 0:
            dwmapi.DwmSetWindowAttribute(
                ctypes.c_void_p(hwnd), 19, ctypes.byref(value), ctypes.sizeof(value)
            )
    except (AttributeError, OSError):
        pass


def set_windows_topmost(hwnd: int, enabled: bool) -> bool:
    """使用 Win32 SetWindowPos 无闪烁切换窗口置顶。"""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        hwnd_topmost = ctypes.c_void_p(-1)
        hwnd_notopmost = ctypes.c_void_p(-2)
        flags = 0x0001 | 0x0002 | 0x0010  # SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE
        user32 = ctypes.windll.user32
        user32.SetWindowPos.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
        ]
        user32.SetWindowPos.restype = ctypes.c_bool
        return bool(
            user32.SetWindowPos(
                ctypes.c_void_p(hwnd),
                hwnd_topmost if enabled else hwnd_notopmost,
                0,
                0,
                0,
                0,
                flags,
            )
        )
    except (AttributeError, OSError):
        return False


def build_stylesheet(dark: bool) -> str:
    """生成浅色 / 深色主题下的现代极简 QSS 样式表。"""
    if dark:
        palette = {
            "bg": "#0F172A",
            "card": "#1E293B",
            "card_border": "#334155",
            "subtle_bg": "#162032",
            "editor_bg": "#0B1220",
            "editor_border": "#334155",
            "editor_focus": "#6366F1",
            "text": "#F8FAFC",
            "text_secondary": "#CBD5E1",
            "text_muted": "#94A3B8",
            "divider": "#2D3B50",
            "version_bg": "#1E1B4B",
            "version_fg": "#A5B4FC",
            "tool_bg": "#1E293B",
            "tool_border": "#334155",
            "tool_hover": "#273449",
            "tool_fg": "#CBD5E1",
            "tool_active_bg": "#312E81",
            "tool_active_border": "#6366F1",
            "tool_active_fg": "#E0E7FF",
            "cta_start": "#6366F1",
            "cta_end": "#3B82F6",
            "cta_hover_start": "#4F46E5",
            "cta_hover_end": "#2563EB",
            "cta_press": "#4338CA",
            "cta_disabled_bg": "#334155",
            "cta_disabled_fg": "#94A3B8",
            "badge_bg": "#273449",
            "badge_border": "#384860",
            "badge_fg": "#CBD5E1",
            "badge_accent_bg": "#1E1B4B",
            "badge_accent_border": "#3730A3",
            "badge_accent_fg": "#C7D2FE",
            "sec_bg": "#273449",
            "sec_border": "#3B4B63",
            "sec_hover": "#334155",
            "sec_fg": "#E2E8F0",
            "idle_bg": "#172033",
            "idle_border": "#2B3A55",
            "idle_fg": "#CBD5E1",
            "idle_dot": "#818CF8",
            "working_bg": "#1E1B4B",
            "working_border": "#3730A3",
            "working_fg": "#C7D2FE",
            "working_dot": "#60A5FA",
            "success_bg": "#06362B",
            "success_border": "#065F46",
            "success_fg": "#6EE7B7",
            "success_dot": "#34D399",
            "error_bg": "#3D1216",
            "error_border": "#7F1D1D",
            "error_fg": "#FCA5A5",
            "error_dot": "#F87171",
            "scroll_handle": "#475569",
            "scroll_hover": "#64748B",
        }
    else:
        palette = {
            "bg": "#F4F6FB",
            "card": "#FFFFFF",
            "card_border": "#E4E9F2",
            "subtle_bg": "#F8FAFC",
            "editor_bg": "#F8FAFC",
            "editor_border": "#DCE3EE",
            "editor_focus": "#4F46E5",
            "text": "#0F172A",
            "text_secondary": "#475569",
            "text_muted": "#64748B",
            "divider": "#E8EDF5",
            "version_bg": "#EEF2FF",
            "version_fg": "#4338CA",
            "tool_bg": "#FFFFFF",
            "tool_border": "#DCE3EE",
            "tool_hover": "#F1F5F9",
            "tool_fg": "#334155",
            "tool_active_bg": "#EEF2FF",
            "tool_active_border": "#818CF8",
            "tool_active_fg": "#3730A3",
            "cta_start": "#4F46E5",
            "cta_end": "#2563EB",
            "cta_hover_start": "#4338CA",
            "cta_hover_end": "#1D4ED8",
            "cta_press": "#3730A3",
            "cta_disabled_bg": "#CBD5E1",
            "cta_disabled_fg": "#64748B",
            "badge_bg": "#F1F5F9",
            "badge_border": "#E2E8F0",
            "badge_fg": "#334155",
            "badge_accent_bg": "#EEF2FF",
            "badge_accent_border": "#C7D2FE",
            "badge_accent_fg": "#3730A3",
            "sec_bg": "#F8FAFC",
            "sec_border": "#D8E0EC",
            "sec_hover": "#EEF2F7",
            "sec_fg": "#1E293B",
            "idle_bg": "#F5F7FF",
            "idle_border": "#DDE3F8",
            "idle_fg": "#334155",
            "idle_dot": "#6366F1",
            "working_bg": "#EEF2FF",
            "working_border": "#C7D2FE",
            "working_fg": "#3730A3",
            "working_dot": "#3B82F6",
            "success_bg": "#ECFDF5",
            "success_border": "#A7F3D0",
            "success_fg": "#047857",
            "success_dot": "#10B981",
            "error_bg": "#FEF2F2",
            "error_border": "#FECACA",
            "error_fg": "#B91C1C",
            "error_dot": "#EF4444",
            "scroll_handle": "#CBD5E1",
            "scroll_hover": "#94A3B8",
        }

    return f"""
    QWidget#rootWindow {{
        background-color: {palette['bg']};
        color: {palette['text']};
        font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
    }}

    QLabel {{
        background: transparent;
        color: {palette['text']};
    }}

    QLabel#appTitle {{
        font-size: 18px;
        font-weight: 700;
        color: {palette['text']};
    }}

    QLabel#versionTag {{
        background-color: {palette['version_bg']};
        color: {palette['version_fg']};
        border-radius: 8px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 600;
    }}

    QLabel#appSubtitle {{
        font-size: 12px;
        color: {palette['text_muted']};
    }}

    QPushButton#toolBtn {{
        background-color: {palette['tool_bg']};
        border: 1px solid {palette['tool_border']};
        border-radius: 9px;
        color: {palette['tool_fg']};
        font-size: 12px;
        font-weight: 500;
        padding: 5px 11px;
    }}

    QPushButton#toolBtn:hover {{
        background-color: {palette['tool_hover']};
    }}

    QPushButton#toolBtn:checked {{
        background-color: {palette['tool_active_bg']};
        border-color: {palette['tool_active_border']};
        color: {palette['tool_active_fg']};
        font-weight: 600;
    }}

    QFrame#mainCard {{
        background-color: {palette['card']};
        border: 1px solid {palette['card_border']};
        border-radius: 16px;
    }}

    QLabel#guideLabel {{
        font-size: 13px;
        color: {palette['text_secondary']};
    }}

    QPushButton#convertBtn {{
        background-color: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 {palette['cta_start']},
            stop: 1 {palette['cta_end']}
        );
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        font-size: 15px;
        font-weight: 600;
        padding: 12px 20px;
    }}

    QPushButton#convertBtn:hover {{
        background-color: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 {palette['cta_hover_start']},
            stop: 1 {palette['cta_hover_end']}
        );
    }}

    QPushButton#convertBtn:pressed {{
        background-color: {palette['cta_press']};
    }}

    QPushButton#convertBtn:disabled {{
        background-color: {palette['cta_disabled_bg']};
        color: {palette['cta_disabled_fg']};
    }}

    QFrame#statusBar {{
        border-radius: 11px;
        border: 1px solid {palette['idle_border']};
        background-color: {palette['idle_bg']};
    }}

    QFrame#statusBar[state="working"] {{
        border-color: {palette['working_border']};
        background-color: {palette['working_bg']};
    }}

    QFrame#statusBar[state="success"] {{
        border-color: {palette['success_border']};
        background-color: {palette['success_bg']};
    }}

    QFrame#statusBar[state="error"] {{
        border-color: {palette['error_border']};
        background-color: {palette['error_bg']};
    }}

    QLabel#statusDot {{
        min-width: 8px;
        max-width: 8px;
        min-height: 8px;
        max-height: 8px;
        border-radius: 4px;
        background-color: {palette['idle_dot']};
    }}

    QLabel#statusDot[state="working"] {{
        background-color: {palette['working_dot']};
    }}

    QLabel#statusDot[state="success"] {{
        background-color: {palette['success_dot']};
    }}

    QLabel#statusDot[state="error"] {{
        background-color: {palette['error_dot']};
    }}

    QLabel#statusText {{
        font-size: 13px;
        font-weight: 500;
        color: {palette['idle_fg']};
    }}

    QLabel#statusText[state="working"] {{
        color: {palette['working_fg']};
    }}

    QLabel#statusText[state="success"] {{
        color: {palette['success_fg']};
    }}

    QLabel#statusText[state="error"] {{
        color: {palette['error_fg']};
    }}

    QLabel#statBadge {{
        background-color: {palette['badge_bg']};
        border: 1px solid {palette['badge_border']};
        color: {palette['badge_fg']};
        border-radius: 9px;
        padding: 3px 9px;
        font-size: 11px;
        font-weight: 500;
    }}

    QLabel#statBadgeAccent {{
        background-color: {palette['badge_accent_bg']};
        border: 1px solid {palette['badge_accent_border']};
        color: {palette['badge_accent_fg']};
        border-radius: 9px;
        padding: 3px 9px;
        font-size: 11px;
        font-weight: 600;
    }}

    QPushButton#secondaryBtn {{
        background-color: {palette['sec_bg']};
        border: 1px solid {palette['sec_border']};
        border-radius: 8px;
        color: {palette['sec_fg']};
        font-size: 12px;
        font-weight: 500;
        padding: 5px 12px;
    }}

    QPushButton#secondaryBtn:hover {{
        background-color: {palette['sec_hover']};
    }}

    QPushButton#secondaryBtn:disabled {{
        opacity: 0.5;
        color: {palette['text_muted']};
    }}

    QFrame#drawerDivider {{
        background-color: {palette['divider']};
        max-height: 1px;
        min-height: 1px;
    }}

    QLabel#drawerTitle {{
        font-size: 12px;
        font-weight: 600;
        color: {palette['text_secondary']};
    }}

    QPlainTextEdit#previewEditor {{
        background-color: {palette['editor_bg']};
        color: {palette['text']};
        border: 1px solid {palette['editor_border']};
        border-radius: 10px;
        padding: 8px 10px;
        selection-background-color: {palette['cta_start']};
        selection-color: #FFFFFF;
    }}

    QPlainTextEdit#previewEditor:focus {{
        border: 1px solid {palette['editor_focus']};
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 2px 4px 0px;
    }}

    QScrollBar::handle:vertical {{
        background: {palette['scroll_handle']};
        border-radius: 4px;
        min-height: 24px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {palette['scroll_hover']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: transparent;
    }}

    QLabel#footerLabel {{
        font-size: 11px;
        color: {palette['text_muted']};
    }}
    """


class Turn2MDWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("rootWindow")
        self.setWindowTitle(APP_NAME)
        self.setMinimumWidth(500)

        self._settings = QSettings(APP_PUBLISHER, APP_NAME)
        self._theme_mode: str = str(self._settings.value("theme_mode", THEME_SYSTEM))
        if self._theme_mode not in THEME_CYCLE:
            self._theme_mode = THEME_SYSTEM
        self._topmost: bool = str(self._settings.value("topmost", "false")).lower() == "true"

        self._preview_expanded = False
        self._last_source_label: str | None = None
        self._anim_group: QParallelAnimationGroup | None = None
        self._collapsed_height = 358

        self._load_app_icon()
        self._build_ui()
        self._bind_shortcuts()
        self._apply_theme()

        # 紧凑初始尺寸，并监听系统深浅色切换
        self.resize(540, self._collapsed_height)
        self.setMinimumHeight(self._collapsed_height)

        app = QApplication.instance()
        if app is not None:
            app.styleHints().colorSchemeChanged.connect(self._on_system_theme_changed)

    def _load_app_icon(self) -> None:
        ico = resource_path("assets/turn2md.ico")
        png = resource_path("assets/turn2md.png")
        if ico.exists():
            self.setWindowIcon(QIcon(str(ico)))
        elif png.exists():
            self.setWindowIcon(QIcon(str(png)))

    def _choose_mono_font(self) -> QFont:
        families = set(QFontDatabase.families())
        for preferred in ("Cascadia Mono", "JetBrains Mono", "Consolas", "Courier New"):
            if preferred in families:
                font = QFont(preferred, 10)
                return font
        font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        font.setPointSize(10)
        return font

    def _build_ui(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(24, 20, 24, 16)
        root_layout.setSpacing(14)

        # ---- 顶部品牌栏 ----
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        icon_label = QLabel()
        icon_label.setFixedSize(40, 40)
        png_path = resource_path("assets/turn2md.png")
        if png_path.exists():
            dpr = self.devicePixelRatioF() or 1.0
            pm = QPixmap(str(png_path)).scaled(
                int(40 * dpr),
                int(40 * dpr),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            pm.setDevicePixelRatio(dpr)
            icon_label.setPixmap(pm)
        header_row.addWidget(icon_label)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_line = QHBoxLayout()
        title_line.setSpacing(8)
        title_label = QLabel(APP_NAME)
        title_label.setObjectName("appTitle")
        version_tag = QLabel(f"v{APP_VERSION}")
        version_tag.setObjectName("versionTag")
        title_line.addWidget(title_label)
        title_line.addWidget(version_tag, 0, Qt.AlignmentFlag.AlignVCenter)
        title_line.addStretch()

        subtitle = QLabel("网页公式与聊天内容一键转 Markdown")
        subtitle.setObjectName("appSubtitle")
        title_col.addLayout(title_line)
        title_col.addWidget(subtitle)
        header_row.addLayout(title_col, 1)

        self.pin_btn = QPushButton("置顶")
        self.pin_btn.setObjectName("toolBtn")
        self.pin_btn.setCheckable(True)
        self.pin_btn.setChecked(self._topmost)
        self.pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pin_btn.setToolTip("保持窗口置顶，方便边看网页边点击转换")
        self.pin_btn.clicked.connect(self._toggle_topmost)
        header_row.addWidget(self.pin_btn)

        self.theme_btn = QPushButton()
        self.theme_btn.setObjectName("toolBtn")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.setToolTip("切换主题：跟随系统 / 浅色 / 深色")
        self.theme_btn.clicked.connect(self._cycle_theme)
        header_row.addWidget(self.theme_btn)

        root_layout.addLayout(header_row)

        # ---- 主卡片 ----
        self.main_card = QFrame()
        self.main_card.setObjectName("mainCard")
        self.card_shadow = QGraphicsDropShadowEffect(self.main_card)
        self.card_shadow.setBlurRadius(26)
        self.card_shadow.setOffset(0, 6)
        self.main_card.setGraphicsEffect(self.card_shadow)

        card_layout = QVBoxLayout(self.main_card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(14)

        guide = QLabel("先在 DeepSeek、ChatGPT 等网页 Ctrl+C 复制，再点击下方按钮转换。")
        guide.setObjectName("guideLabel")
        guide.setWordWrap(True)
        card_layout.addWidget(guide)

        self.convert_btn = QPushButton("转换剪贴板为 Markdown")
        self.convert_btn.setObjectName("convertBtn")
        self.convert_btn.setMinimumHeight(48)
        self.convert_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.convert_btn.clicked.connect(self.convert_clipboard)
        card_layout.addWidget(self.convert_btn)

        # 状态提示条
        self.status_bar = QFrame()
        self.status_bar.setObjectName("statusBar")
        self.status_bar.setProperty("state", "idle")
        status_layout = QHBoxLayout(self.status_bar)
        status_layout.setContentsMargins(12, 10, 12, 10)
        status_layout.setSpacing(9)

        self.status_dot = QLabel()
        self.status_dot.setObjectName("statusDot")
        self.status_dot.setProperty("state", "idle")
        status_layout.addWidget(self.status_dot, 0, Qt.AlignmentFlag.AlignVCenter)

        self.status_label = QLabel("等待转换：请先在网页中复制聊天内容")
        self.status_label.setObjectName("statusText")
        self.status_label.setProperty("state", "idle")
        self.status_label.setWordWrap(True)
        status_layout.addWidget(self.status_label, 1)
        card_layout.addWidget(self.status_bar)

        # 统计徽章 + 展开预览开关行
        meta_row = QHBoxLayout()
        meta_row.setSpacing(8)

        self.source_badge = QLabel("来源 · 待检测")
        self.source_badge.setObjectName("statBadgeAccent")
        self.formula_badge = QLabel("公式 · 0")
        self.formula_badge.setObjectName("statBadge")
        self.char_badge = QLabel("字符 · 0")
        self.char_badge.setObjectName("statBadge")

        meta_row.addWidget(self.source_badge)
        meta_row.addWidget(self.formula_badge)
        meta_row.addWidget(self.char_badge)
        meta_row.addStretch()

        self.toggle_preview_btn = QPushButton("展开预览 ▾")
        self.toggle_preview_btn.setObjectName("secondaryBtn")
        self.toggle_preview_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_preview_btn.clicked.connect(self.toggle_preview)
        meta_row.addWidget(self.toggle_preview_btn)
        card_layout.addLayout(meta_row)

        # ---- 可折叠预览抽屉 ----
        self.preview_drawer = QWidget()
        self.preview_drawer.setMaximumHeight(0)
        self.preview_drawer.setVisible(False)
        self.preview_drawer.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        drawer_layout = QVBoxLayout(self.preview_drawer)
        drawer_layout.setContentsMargins(0, 4, 0, 0)
        drawer_layout.setSpacing(10)

        divider = QFrame()
        divider.setObjectName("drawerDivider")
        drawer_layout.addWidget(divider)

        drawer_bar = QHBoxLayout()
        drawer_bar.setSpacing(8)
        drawer_title = QLabel("Markdown 预览（支持直接微调）")
        drawer_title.setObjectName("drawerTitle")
        drawer_bar.addWidget(drawer_title)
        drawer_bar.addStretch()

        self.copy_again_btn = QPushButton("重新复制")
        self.copy_again_btn.setObjectName("secondaryBtn")
        self.copy_again_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_again_btn.setEnabled(False)
        self.copy_again_btn.clicked.connect(self.copy_preview_to_clipboard)
        drawer_bar.addWidget(self.copy_again_btn)

        self.save_md_btn = QPushButton("另存为 .md")
        self.save_md_btn.setObjectName("secondaryBtn")
        self.save_md_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_md_btn.setEnabled(False)
        self.save_md_btn.clicked.connect(self.save_markdown_file)
        drawer_bar.addWidget(self.save_md_btn)
        drawer_layout.addLayout(drawer_bar)

        self.preview_editor = QPlainTextEdit()
        self.preview_editor.setObjectName("previewEditor")
        self.preview_editor.setFont(self._choose_mono_font())
        self.preview_editor.setPlaceholderText(
            "转换后的 Markdown 将显示在这里，你也可以手动微调后重新复制或保存为 .md 文件……"
        )
        self.preview_editor.textChanged.connect(self._on_preview_text_changed)
        drawer_layout.addWidget(self.preview_editor, 1)

        card_layout.addWidget(self.preview_drawer, 1)
        root_layout.addWidget(self.main_card, 1)

        # ---- 底部快捷提示 ----
        footer = QLabel(f"快捷键 Ctrl + Enter 立即转换  ·  结果自动写回剪贴板  ·  {APP_PUBLISHER}")
        footer.setObjectName("footerLabel")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root_layout.addWidget(footer)

    def _bind_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+Return"), self, activated=self.convert_clipboard)
        QShortcut(QKeySequence("Ctrl+Enter"), self, activated=self.convert_clipboard)
        QShortcut(QKeySequence("Ctrl+S"), self, activated=self._shortcut_save)

    def _shortcut_save(self) -> None:
        if self.preview_editor.toPlainText().strip():
            self.save_markdown_file()

    def _effective_dark(self) -> bool:
        if self._theme_mode == THEME_DARK:
            return True
        if self._theme_mode == THEME_LIGHT:
            return False
        return detect_windows_dark_mode()

    def _update_theme_button_label(self) -> None:
        labels = {
            THEME_SYSTEM: "◐ 自动",
            THEME_LIGHT: "☀ 浅色",
            THEME_DARK: "☾ 深色",
        }
        self.theme_btn.setText(labels[self._theme_mode])

    def _apply_theme(self) -> None:
        dark = self._effective_dark()
        self._update_theme_button_label()
        self.setStyleSheet(build_stylesheet(dark))
        self.card_shadow.setColor(QColor(0, 0, 0, 75 if dark else 18))
        if self.isVisible():
            apply_windows_titlebar_theme(int(self.winId()), dark)

    def _on_system_theme_changed(self, _scheme: object = None) -> None:
        if self._theme_mode == THEME_SYSTEM:
            self._apply_theme()

    def _cycle_theme(self) -> None:
        idx = THEME_CYCLE.index(self._theme_mode)
        self._theme_mode = THEME_CYCLE[(idx + 1) % len(THEME_CYCLE)]
        self._settings.setValue("theme_mode", self._theme_mode)
        self._apply_theme()

    def _toggle_topmost(self, checked: bool) -> None:
        self._topmost = bool(checked)
        self._settings.setValue("topmost", "true" if self._topmost else "false")
        self._apply_topmost()

    def _apply_topmost(self) -> None:
        self.pin_btn.setText("已置顶" if self._topmost else "置顶")
        if self.isVisible() and set_windows_topmost(int(self.winId()), self._topmost):
            return
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self._topmost)
        if self.isVisible():
            self.show()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        apply_windows_titlebar_theme(int(self.winId()), self._effective_dark())
        if self._topmost:
            set_windows_topmost(int(self.winId()), True)
            self.pin_btn.setText("已置顶")

    def _set_status(self, state: str, message: str) -> None:
        for widget in (self.status_bar, self.status_dot, self.status_label):
            widget.setProperty("state", state)
            widget.style().unpolish(widget)
            widget.style().polish(widget)
        self.status_label.setText(message)

    def _update_stats(self, text: str, source_label: str | None = None) -> tuple[int, int]:
        if source_label is not None:
            self._last_source_label = source_label
        display_cnt, inline_cnt = count_markdown_formulas(text)
        total_formulas = display_cnt + inline_cnt
        char_cnt = len(text.rstrip("\n"))

        src = self._last_source_label or "手动编辑"
        self.source_badge.setText(f"来源 · {src}")
        self.formula_badge.setText(f"公式 · {total_formulas} 个")
        self.char_badge.setText(f"字符 · {char_cnt:,}")

        has_text = bool(text.strip())
        self.copy_again_btn.setEnabled(has_text)
        self.save_md_btn.setEnabled(has_text)
        return total_formulas, char_cnt

    def _on_preview_text_changed(self) -> None:
        text = self.preview_editor.toPlainText()
        if text or self._last_source_label is not None:
            self._update_stats(text)

    def toggle_preview(self) -> None:
        if self._anim_group and self._anim_group.state() == QParallelAnimationGroup.State.Running:
            return

        expanding = not self._preview_expanded
        self._preview_expanded = expanding
        self.toggle_preview_btn.setText("收起预览 ▴" if expanding else "展开预览 ▾")

        group = QParallelAnimationGroup(self)
        drawer_anim = QPropertyAnimation(self.preview_drawer, b"maximumHeight")
        drawer_anim.setDuration(220)
        drawer_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        win_anim = QPropertyAnimation(self, b"maximumHeight")
        win_anim.setDuration(220)
        win_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        win_min_anim = QPropertyAnimation(self, b"minimumHeight")
        win_min_anim.setDuration(220)
        win_min_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        if expanding:
            self._collapsed_height = max(340, self.height())
            target_win_h = self._collapsed_height + PREVIEW_EXPANDED_HEIGHT
            self.preview_drawer.setVisible(True)

            drawer_anim.setStartValue(0)
            drawer_anim.setEndValue(PREVIEW_EXPANDED_HEIGHT)

            win_anim.setStartValue(self._collapsed_height)
            win_anim.setEndValue(target_win_h)
            win_min_anim.setStartValue(self._collapsed_height)
            win_min_anim.setEndValue(target_win_h)

            def on_expand_done() -> None:
                self.preview_drawer.setMaximumHeight(16777215)
                self.setMaximumHeight(16777215)
                self.setMinimumHeight(520)

            group.finished.connect(on_expand_done)
        else:
            current_drawer_h = max(PREVIEW_EXPANDED_HEIGHT, self.preview_drawer.height())
            current_win_h = self.height()
            target_win_h = self._collapsed_height

            drawer_anim.setStartValue(current_drawer_h)
            drawer_anim.setEndValue(0)

            win_anim.setStartValue(current_win_h)
            win_anim.setEndValue(target_win_h)
            win_min_anim.setStartValue(min(current_win_h, self.minimumHeight()))
            win_min_anim.setEndValue(target_win_h)

            def on_collapse_done() -> None:
                self.preview_drawer.setVisible(False)
                self.setMaximumHeight(16777215)
                self.setMinimumHeight(target_win_h)
                self.resize(self.width(), target_win_h)

            group.finished.connect(on_collapse_done)

        group.addAnimation(drawer_anim)
        group.addAnimation(win_anim)
        group.addAnimation(win_min_anim)
        self._anim_group = group
        group.start()

    def convert_clipboard(self) -> None:
        self.convert_btn.setEnabled(False)
        self._set_status("working", "正在读取剪贴板并修复 LaTeX 公式……")
        QApplication.processEvents()
        try:
            result, used_html = convert_windows_clipboard()
            source_label = "网页 HTML" if used_html else "纯文本"
            self.preview_editor.blockSignals(True)
            self.preview_editor.setPlainText(result)
            self.preview_editor.blockSignals(False)

            total_formulas, char_cnt = self._update_stats(result, source_label=source_label)
            self._set_status(
                "success",
                f"转换成功，已自动写回剪贴板（{source_label} · {total_formulas} 个公式 · {char_cnt:,} 字符）",
            )
        except (ClipboardError, OSError, RuntimeError) as exc:
            self._set_status("error", f"转换失败：{exc}")
        except Exception as exc:
            self._set_status("error", "转换失败：发生未预期错误")
            QMessageBox.critical(self, APP_NAME, f"发生未预期错误：\n{exc}")
        finally:
            self.convert_btn.setEnabled(True)

    def copy_preview_to_clipboard(self) -> None:
        text = self.preview_editor.toPlainText()
        if not text.strip():
            return
        try:
            write_windows_clipboard(text)
            self._set_status("success", "已将当前预览区 Markdown 重新复制到剪贴板")
            self.copy_again_btn.setText("已复制 ✓")
            QTimer.singleShot(1600, lambda: self.copy_again_btn.setText("重新复制"))
        except (ClipboardError, OSError) as exc:
            self._set_status("error", f"复制失败：{exc}")

    def save_markdown_file(self) -> None:
        text = self.preview_editor.toPlainText()
        if not text.strip():
            return
        default_name = f"turn2md-{datetime.now().strftime('%Y%m%d-%H%M%S')}.md"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "另存为 Markdown 文件",
            default_name,
            "Markdown 文件 (*.md);;所有文件 (*.*)",
        )
        if not file_path:
            return
        try:
            Path(file_path).write_text(text, encoding="utf-8")
            self._set_status("success", f"已保存至：{Path(file_path).name}")
        except OSError as exc:
            self._set_status("error", f"保存失败：{exc}")


def main() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except (AttributeError, OSError):
            pass

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_PUBLISHER)

    ico = resource_path("assets/turn2md.ico")
    if ico.exists():
        app.setWindowIcon(QIcon(str(ico)))

    window = Turn2MDWindow()
    window.show()
    raise SystemExit(app.exec())


if __name__ == "__main__":
    main()
