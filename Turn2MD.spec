# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

ROOT = Path(SPECPATH)

a = Analysis(
    ['turn2md_gui.pyw'],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        ('assets/turn2md.ico', 'assets'),
        ('assets/turn2md.png', 'assets'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除 Anaconda 常见重型库与未使用的 Qt 模块，显著减小安装包体积
        'tkinter',
        '_tkinter',
        'PIL',
        'numpy',
        'pandas',
        'scipy',
        'matplotlib',
        'IPython',
        'jupyter',
        'notebook',
        'pytest',
        'PyQt5',
        'PyQt6',
        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtQuickWidgets',
        'PySide6.QtNetwork',
        'PySide6.QtSql',
        'PySide6.QtSvg',
        'PySide6.QtSvgWidgets',
        'PySide6.QtOpenGL',
        'PySide6.QtOpenGLWidgets',
        'PySide6.QtPrintSupport',
        'PySide6.QtDBus',
        'PySide6.QtTest',
        'PySide6.QtXml',
        'PySide6.QtConcurrent',
    ],
    noarchive=False,
    optimize=1,
)

# 过滤未使用的 Qt 插件/翻译，进一步精简安装目录
_DROP_SUBSTRINGS = (
    'qt6network',
    'qt6qml',
    'qt6quick',
    'qt6svg',
    'qt6sql',
    'qt6opengl',
    'qt6pdf',
    'qt6virtualkeyboard',
    'opengl32sw.dll',
    'd3dcompiler_',
)


def _keep_entry(entry):
    dest = entry[0].lower().replace('\\', '/')
    if any(token in dest for token in _DROP_SUBSTRINGS):
        return False
    if 'pyside6/translations/' in dest and not (
        'zh_cn' in dest or 'qtbase_zh' in dest or 'qt_zh' in dest
    ):
        return False
    return True


a.binaries = [b for b in a.binaries if _keep_entry(b)]
a.datas = [d for d in a.datas if _keep_entry(d)]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Turn2MD',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / 'assets' / 'turn2md.ico'),
    version=str(ROOT / 'installer' / 'version_info.txt'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='Turn2MD',
)
