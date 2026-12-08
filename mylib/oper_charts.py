# coding=utf-8
"""漫游结果出图（不依赖 pandas，便于 PyInstaller 瘦身）。"""

from __future__ import annotations

import warnings
from typing import Dict, List, Sequence, Tuple

import matplotlib.pyplot as plt
import xlrd
from tcp_remote.report_excel import print2

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
warnings.filterwarnings('ignore')


def _cell_empty(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and value != value:  # NaN
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def safe_convert_to_float(value) -> float:
    """安全地将值转换为浮点数，失败则返回 0.0。"""
    try:
        if _cell_empty(value):
            return 0.0
        return float(value)
    except (ValueError, TypeError):
        print2('获取错误', value)
        return 0.0


def _sheet_cell(sheet, row: int, col: int):
    if row >= sheet.nrows or col >= sheet.ncols:
        return None
    return sheet.cell_value(row, col)


def load_roaming_rows(file_path: str, start_row: int = 2) -> Tuple[Dict[str, List], object]:
    """从「打流结果」表读取漫游路径与速率，返回 (数据字典, sheet)。"""
    book = xlrd.open_workbook(file_path)
    sheet = book.sheet_by_name('打流结果')
    start_points: List[str] = []
    end_points: List[str] = []
    download_rates: List[float] = []
    upload_rates: List[float] = []
    move_times: List[float] = []
    for i in range(start_row, sheet.nrows):
        start = _sheet_cell(sheet, i, 1)
        end = _sheet_cell(sheet, i, 2)
        if _cell_empty(start) and _cell_empty(end):
            break
        start_points.append(str(start) if not _cell_empty(start) else f'未知起点{i - 4}')
        end_points.append(str(end) if not _cell_empty(end) else f'未知终点{i - 4}')
        download_rates.append(safe_convert_to_float(_sheet_cell(sheet, i, 5)))
        upload_rates.append(safe_convert_to_float(_sheet_cell(sheet, i, 6)))
        move_times.append(safe_convert_to_float(_sheet_cell(sheet, i, 9)))
    data = {
        '起点': start_points,
        '终点': end_points,
        'wifi发送/下载速率': download_rates,
        'wifi接收/上传速率': upload_rates,
        '移动时间': move_times,
        '路径': [f'{s} → {e}' for s, e in zip(start_points, end_points)],
    }
    return data, sheet


def _xtick_style(num_points: int) -> Tuple[int, float, int]:
    if num_points <= 6:
        return 15, 0.18, 11
    if num_points <= 10:
        return 30, 0.2, 10
    if num_points <= 15:
        return 45, 0.22, 9
    return 60, 0.25, 8


def _annotate_points(ax, x_positions, downloads, uploads, move_times):
    for x, download, upload, move_t in zip(x_positions, downloads, uploads, move_times):
        ax.annotate(
            f'{move_t}s', xy=(x, download), xytext=(0, 25),
            textcoords='offset points', ha='center', va='bottom',
            bbox=dict(
                boxstyle='round,pad=0.2', facecolor='#FFF9C4', alpha=0.9,
                edgecolor='#FFB74D', linewidth=1.5,
            ),
            fontsize=10, fontweight='bold', color='#E65100',
        )
        ax.annotate(
            f'{download:.2f}', xy=(x, download), xytext=(0, 10),
            textcoords='offset points', ha='center', va='bottom',
            fontsize=9, color='#FF6B6B', fontweight='bold',
        )
        ax.annotate(
            f'{upload:.2f}', xy=(x, upload), xytext=(0, -15),
            textcoords='offset points', ha='center', va='top',
            fontsize=9, color='#4A90E2', fontweight='bold',
        )


def _plot_rate_lines(ax, x_positions, downloads, uploads):
    ax.plot(
        x_positions, downloads, 'o-', color='#FF6B6B', linewidth=3, markersize=12,
        markerfacecolor='white', markeredgewidth=2.5, markeredgecolor='#FF6B6B',
        label='wifi发送/下载', zorder=3,
    )
    ax.plot(
        x_positions, uploads, 's-', color='#4A90E2', linewidth=3, markersize=12,
        markerfacecolor='white', markeredgewidth=2.5, markeredgecolor='#4A90E2',
        label='wifi接收/上传', zorder=3,
    )
    ax.fill_between(x_positions, downloads, alpha=0.1, color='#FF6B6B', zorder=1)
    ax.fill_between(x_positions, uploads, alpha=0.1, color='#4A90E2', zorder=1)


def _style_axes(ax, paths, downloads, uploads, title_info: str):
    x_positions = list(range(len(paths)))
    ax.set_xticks(x_positions)
    ax.set_xticklabels(paths, fontweight='bold')
    rotation, bottom_margin, fontsize = _xtick_style(len(paths))
    plt.setp(ax.get_xticklabels(), rotation=rotation, ha='right', fontsize=fontsize)
    if len(paths) > 15:
        for i, label in enumerate(ax.get_xticklabels()):
            if i % 2 != 0:
                label.set_visible(False)
    plt.subplots_adjust(bottom=bottom_margin)
    max_rate = max(max(downloads or [0]), max(uploads or [0]))
    ax.set_ylim(-1, max_rate + 3)
    yticks = list(range(0, int(max_rate) + 2))
    ax.set_yticks(yticks)
    ax.set_yticklabels([f'{y:.0f}' for y in yticks], fontsize=10)
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5, axis='y')
    ax.axhline(y=5, color='gray', linestyle=':', alpha=0.7, linewidth=1.5)
    for i in range(len(paths)):
        color = '#F8F9FA' if i % 2 == 0 else '#E9ECEF'
        ax.axvspan(i - 0.2, i + 0.2, alpha=0.3, color=color, zorder=0)
    ax.set_title(title_info, fontsize=16, fontweight='bold', pad=25)
    ax.set_ylabel('速率 (Mbps)', fontsize=13, fontweight='bold', labelpad=10)
    ax.set_xlabel('漫游路径', fontsize=13, fontweight='bold', labelpad=15)
    ax.legend(
        loc='upper right', fontsize=12, framealpha=0.95, edgecolor='black',
        fancybox=True, shadow=True,
    )
    avg_download = sum(downloads) / len(downloads) if downloads else 0.0
    avg_upload = sum(uploads) / len(uploads) if uploads else 0.0
    stats_text = f'平均下载: {avg_download:.2f} Mbps\n平均上传: {avg_upload:.2f} Mbps'
    ax.text(
        0.99, 1.12, stats_text, transform=ax.transAxes, ha='right', va='top',
        fontsize=11,
        bbox=dict(
            boxstyle='round,pad=0.5', facecolor='#E3F2FD', alpha=0.95,
            edgecolor='#1976D2', linewidth=2,
        ),
        linespacing=1.6,
    )


def _draw_rate_chart(data: Dict[str, Sequence], title_info: str):
    downloads = list(data['wifi发送/下载速率'])
    uploads = list(data['wifi接收/上传速率'])
    move_times = list(data['移动时间'])
    paths = list(data['路径'])
    x_positions = list(range(len(paths)))
    fig, ax = plt.subplots(figsize=(16, 9))
    _plot_rate_lines(ax, x_positions, downloads, uploads)
    _annotate_points(ax, x_positions, downloads, uploads, move_times)
    _style_axes(ax, paths, downloads, uploads, title_info)
    return fig


def save_roaming_charts_png(file_path: str) -> str:
    try:
        data, _sheet = load_roaming_rows(file_path)
    except Exception as err:
        raise Exception(f'读取Excel文件时出错: {err}') from err
    print2(f'共读取了 {len(data["起点"])} 行数据')
    title_info = 'WiFi漫游测试：下载/上传速率变化曲线'
    fig = _draw_rate_chart(data, title_info)
    chart1_png = f'{file_path.replace(".xls", ".png")}'
    fig.savefig(chart1_png, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print2(f'速率曲线图已保存: {chart1_png}')
    return chart1_png
