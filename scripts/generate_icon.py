"""生成 Turn2MD 品牌图标与 Inno Setup 安装向导素材。"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def _qimage_to_pil(image: QImage) -> Image.Image:
    converted = image.convertToFormat(QImage.Format.Format_RGBA8888)
    raw = converted.constBits().tobytes()
    return Image.frombytes("RGBA", (converted.width(), converted.height()), raw)


def render_app_icon(size: int) -> QImage:
    """使用 Qt 高质量抗锯齿绘制现代圆角品牌图标。"""
    image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    s = float(size)
    pad = s * 0.055
    rect = QRectF(pad, pad, s - 2 * pad, s - 2 * pad)
    radius = rect.width() * 0.24

    # 1. 主体圆角渐变底板（靛蓝 -> 电光蓝 -> 青蓝）
    bg_path = QPainterPath()
    bg_path.addRoundedRect(rect, radius, radius)

    bg_grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
    bg_grad.setColorAt(0.0, QColor("#4338CA"))
    bg_grad.setColorAt(0.52, QColor("#4F46E5"))
    bg_grad.setColorAt(1.0, QColor("#0284C7"))
    painter.fillPath(bg_path, bg_grad)

    # 2. 顶部柔和高光径向光晕
    glow = QRadialGradient(
        QPointF(rect.left() + rect.width() * 0.28, rect.top() + rect.height() * 0.16),
        rect.width() * 0.78,
    )
    glow.setColorAt(0.0, QColor(255, 255, 255, 58))
    glow.setColorAt(0.55, QColor(125, 211, 252, 18))
    glow.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.save()
    painter.setClipPath(bg_path)
    painter.fillRect(rect, glow)

    # 3. 微妙内描边（提升精致质感）
    border_pen = QPen(QColor(255, 255, 255, 52), max(1.0, s * 0.018))
    painter.setPen(border_pen)
    inset = max(0.8, s * 0.012)
    inner_rect = rect.adjusted(inset, inset, -inset, -inset)
    painter.drawRoundedRect(inner_rect, radius - inset, radius - inset)

    # 4. 前景核心图形：现代几何 "M" + 转换下箭头（经典 Markdown 识别度）
    stroke = max(1.6, s * 0.088)
    glyph_pen = QPen(
        QColor("#FFFFFF"),
        stroke,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )

    # 阴影层（微弱投影增加立体层次）
    shadow_offset = s * 0.022
    shadow_pen = QPen(
        QColor(15, 23, 42, 68),
        stroke,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )

    # "M" 折线坐标（占左侧主体）
    m_path = QPainterPath()
    m_path.moveTo(s * 0.22, s * 0.69)
    m_path.lineTo(s * 0.22, s * 0.34)
    m_path.lineTo(s * 0.39, s * 0.54)
    m_path.lineTo(s * 0.56, s * 0.34)
    m_path.lineTo(s * 0.56, s * 0.69)

    # 下箭头坐标（右侧）
    arrow_x = s * 0.755
    arrow_path = QPainterPath()
    arrow_path.moveTo(arrow_x, s * 0.38)
    arrow_path.lineTo(arrow_x, s * 0.675)

    arrow_head = QPainterPath()
    arrow_head.moveTo(arrow_x - s * 0.085, s * 0.585)
    arrow_head.lineTo(arrow_x, s * 0.69)
    arrow_head.lineTo(arrow_x + s * 0.085, s * 0.585)

    # 绘制投影
    painter.save()
    painter.translate(0, shadow_offset)
    painter.setPen(shadow_pen)
    painter.drawPath(m_path)
    painter.drawPath(arrow_path)
    painter.drawPath(arrow_head)
    painter.restore()

    # 绘制主线条
    painter.setPen(glyph_pen)
    painter.drawPath(m_path)

    # 箭头采用清爽浅青白，呼应“转换/公式”语义
    accent_pen = QPen(
        QColor("#E0F2FE"),
        stroke * 0.92,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )
    painter.setPen(accent_pen)
    painter.drawPath(arrow_path)
    painter.drawPath(arrow_head)

    # 5. 右上角精致四角星芒（代表公式 / AI 聊天内容提炼）
    if size >= 24:
        cx, cy = s * 0.785, s * 0.205
        outer_r = s * 0.076
        inner_r = outer_r * 0.34
        star = QPainterPath()
        for i in range(8):
            angle = math.radians(i * 45 - 90)
            r = outer_r if i % 2 == 0 else inner_r
            px = cx + r * math.cos(angle)
            py = cy + r * math.sin(angle)
            if i == 0:
                star.moveTo(px, py)
            else:
                star.lineTo(px, py)
        star.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(star, QColor("#7DD3FC"))

    painter.restore()
    painter.end()
    return image


def render_wizard_banner(width: int = 164, height: int = 314) -> Image.Image:
    """生成 Inno Setup 左侧欢迎横幅（164x314 BMP）。"""
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor("#1E1B4B"))

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    grad = QLinearGradient(0, 0, width, height)
    grad.setColorAt(0.0, QColor("#312E81"))
    grad.setColorAt(0.5, QColor("#4338CA"))
    grad.setColorAt(1.0, QColor("#0369A1"))
    painter.fillRect(0, 0, width, height, grad)

    # 柔和装饰圆环
    orb = QRadialGradient(QPointF(width * 0.85, height * 0.14), width * 0.9)
    orb.setColorAt(0.0, QColor(125, 211, 252, 72))
    orb.setColorAt(1.0, QColor(125, 211, 252, 0))
    painter.fillRect(0, 0, width, height, orb)

    orb2 = QRadialGradient(QPointF(width * 0.15, height * 0.88), width * 0.85)
    orb2.setColorAt(0.0, QColor(165, 180, 252, 65))
    orb2.setColorAt(1.0, QColor(165, 180, 252, 0))
    painter.fillRect(0, 0, width, height, orb2)

    # 居中图标
    icon_img = render_app_icon(96)
    painter.drawImage(int((width - 96) / 2), 46, icon_img)

    # 品牌标题
    painter.setPen(QColor("#FFFFFF"))
    title_font = QFont("Microsoft YaHei UI", 13, QFont.Weight.Bold)
    painter.setFont(title_font)
    painter.drawText(QRectF(12, 156, width - 24, 28), Qt.AlignmentFlag.AlignCenter, "Turn2MD")

    painter.setPen(QColor(224, 242, 254, 215))
    sub_font = QFont("Microsoft YaHei UI", 8)
    painter.setFont(sub_font)
    painter.drawText(
        QRectF(14, 188, width - 28, 44),
        Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap,
        "网页公式与聊天\n一键转 Markdown",
    )

    # 底部装饰公式标签
    pill_rect = QRectF(26, height - 48, width - 52, 22)
    pill_path = QPainterPath()
    pill_path.addRoundedRect(pill_rect, 11, 11)
    painter.fillPath(pill_path, QColor(255, 255, 255, 28))
    painter.setPen(QColor(224, 242, 254, 230))
    mono_font = QFont("Consolas", 8)
    painter.setFont(mono_font)
    painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, "$LaTeX$ -> .md")

    painter.end()
    return _qimage_to_pil(image).convert("RGB")


def render_wizard_small(width: int = 55, height: int = 58) -> Image.Image:
    """生成 Inno Setup 顶部小徽标（55x58 BMP）。"""
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(QColor("#FFFFFF"))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    icon_img = render_app_icon(48)
    painter.drawImage(int((width - 48) / 2), int((height - 48) / 2), icon_img)
    painter.end()
    return _qimage_to_pil(image).convert("RGB")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    app = QGuiApplication.instance() or QGuiApplication([])

    # 保存高分辨率 PNG（供窗口头图与文档复用）
    icon_256 = render_app_icon(256)
    png_path = ASSETS_DIR / "turn2md.png"
    icon_256.save(str(png_path), "PNG")

    # 按不同尺寸单独渲染再合并为多分辨率 .ico，确保 16px/32px 像素级锐利
    pil_frames = [_qimage_to_pil(render_app_icon(sz)) for sz in ICO_SIZES]
    ico_path = ASSETS_DIR / "turn2md.ico"
    pil_frames[-1].save(
        ico_path,
        format="ICO",
        append_images=pil_frames[:-1],
    )

    # 生成 Inno Setup 专属安装向导横幅和小图
    render_wizard_banner().save(ASSETS_DIR / "wizard_banner.bmp", format="BMP")
    render_wizard_small().save(ASSETS_DIR / "wizard_small.bmp", format="BMP")

    print(f"Generated assets in {ASSETS_DIR}:")
    for p in sorted(ASSETS_DIR.iterdir()):
        print(f"  - {p.name} ({p.stat().st_size} bytes)")
    del app


if __name__ == "__main__":
    main()
