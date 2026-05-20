#coding=utf-8
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from datetime import datetime
import warnings
from tcp_remote.report_excel import print2
# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
# 方法3：完全禁用所有警告（不推荐，但最简单）
warnings.filterwarnings("ignore")
# 创建保存图片的目录
# 从Excel文件读取数据
# file_path = 'roaming_report260318_172429.xls'

def save_roaming_charts_png(file_path):
    # save_dir = 'report/report'
    # if not os.path.exists(save_dir):
    #     os.makedirs(save_dir)
    #     print2(f"创建图片保存目录: {save_dir}")

    def safe_convert_to_float(value):
        """安全地将值转换为浮点数，如果转换失败则返回0.0"""
        try:
            if pd.isna(value) or value is None:
                return 0.0
            return float(value)
        except (ValueError, TypeError):
            print2('获取错误', value)
            return 0.0

    try:
        # 读取Excel文件
        df_raw = pd.read_excel(file_path, sheet_name='打流结果', header=None)

        # 提取数据
        start_points = []
        end_points = []
        download_rates = []
        upload_rates = []
        move_times = []

        # 找到数据开始的行（跳过表头）
        start_row = 2  # 数据从第6行开始（索引5）

        # 遍历所有行，直到遇到空行或结束
        for i in range(start_row, len(df_raw) - start_row+2):
            # 检查这一行是否有有效数据（检查起点或终点是否为空）
            if pd.isna(df_raw.iloc[i, 1]) and pd.isna(df_raw.iloc[i, 2]):
                # 如果起点和终点都为空，认为数据结束
                break

            # 提取起点和终点
            start = df_raw.iloc[i, 1] if not pd.isna(df_raw.iloc[i, 1]) else f"未知起点{i - 4}"
            end = df_raw.iloc[i, 2] if not pd.isna(df_raw.iloc[i, 2]) else f"未知终点{i - 4}"
            start_points.append(str(start))
            end_points.append(str(end))

            # 提取速率和时间数据
            download_rates.append(safe_convert_to_float(df_raw.iloc[i, 5]))
            upload_rates.append(safe_convert_to_float(df_raw.iloc[i, 6]))
            move_times.append(safe_convert_to_float(df_raw.iloc[i, 9]))

        print2(f"共读取了 {len(start_points)} 行数据")

        # 创建DataFrame
        df = pd.DataFrame({
            '起点': start_points,
            '终点': end_points,
            'wifi发送/下载速率': download_rates,
            'wifi接收/上传速率': upload_rates,
            '移动时间': move_times
        })
        # print2('df', {
        #     '起点': start_points,
        #     '终点': end_points,
        #     'wifi发送/下载速率': download_rates,
        #     'wifi接收/上传速率': upload_rates,
        #     '移动时间': move_times
        # })

    except Exception as e:
        raise Exception(f"读取Excel文件时出错: {e}")
        print2("使用示例数据作为备用...")
        # data = {
        #     '起点': ['虚拟0', '虚拟1', '距离测试点7', '距离测试点6'],
        #     '终点': ['虚拟1', '距离测试点7', '距离测试点6', '虚拟点1'],
        #     'wifi发送/下载速率': [9.95, 3.24, 4.99, 4.58],
        #     'wifi接收/上传速率': [4.17, 0.61, 0.53, 2.89],
        #     '移动时间': [21.3, 12.2, 24.2, 12.3]
        # }
        # df = pd.DataFrame(data)

    # 创建路径列
    df['路径'] = df['起点'] + ' → ' + df['终点']

    # ==================== 第一个图表：速率曲线图 ====================
    fig, ax = plt.subplots(figsize=(16, 9))

    # X轴位置
    x_positions = np.arange(len(df))

    # 绘制下载和上传曲线
    line1 = ax.plot(x_positions, df['wifi发送/下载速率'], 'o-', color='#FF6B6B', linewidth=3, markersize=12,
                    markerfacecolor='white', markeredgewidth=2.5, markeredgecolor='#FF6B6B',
                    label='wifi发送/下载', zorder=3)
    line2 = ax.plot(x_positions, df['wifi接收/上传速率'], 's-', color='#4A90E2', linewidth=3, markersize=12,
                    markerfacecolor='white', markeredgewidth=2.5, markeredgecolor='#4A90E2',
                    label='wifi接收/上传', zorder=3)

    # 填充区域
    ax.fill_between(x_positions, df['wifi发送/下载速率'], alpha=0.1, color='#FF6B6B', zorder=1)
    ax.fill_between(x_positions, df['wifi接收/上传速率'], alpha=0.1, color='#4A90E2', zorder=1)

    # 在每个数据点上标注移动时间
    for i, (x, download, upload, time) in enumerate(
            zip(x_positions, df['wifi发送/下载速率'], df['wifi接收/上传速率'], df['移动时间'])):
        # 在下载点上方标注移动时间
        ax.annotate(f'{time}s',
                    xy=(x, download),
                    xytext=(0, 25),
                    textcoords='offset points',
                    ha='center', va='bottom',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='#FFF9C4', alpha=0.9,
                              edgecolor='#FFB74D', linewidth=1.5),
                    fontsize=10, fontweight='bold', color='#E65100')

        # 标注速率数值
        ax.annotate(f'{download:.2f}',
                    xy=(x, download),
                    xytext=(0, 10),
                    textcoords='offset points',
                    ha='center', va='bottom',
                    fontsize=9, color='#FF6B6B', fontweight='bold')

        ax.annotate(f'{upload:.2f}',
                    xy=(x, upload),
                    xytext=(0, -15),
                    textcoords='offset points',
                    ha='center', va='top',
                    fontsize=9, color='#4A90E2', fontweight='bold')

    # 设置X轴标签 - 使用plt.setp优化显示
    ax.set_xticks(x_positions)
    ax.set_xticklabels(df['路径'], fontweight='bold')

    # 动态调整标签显示
    num_points = len(df)
    if num_points <= 6:
        # 点数少，正常显示
        plt.setp(ax.get_xticklabels(), rotation=15, ha='right', fontsize=11)
        bottom_margin = 0.18
    elif num_points <= 10:
        # 点数中等，加大旋转角度
        plt.setp(ax.get_xticklabels(), rotation=30, ha='right', fontsize=10)
        bottom_margin = 0.2
    elif num_points <= 15:
        # 点数较多，进一步旋转并减小字体
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=9)
        bottom_margin = 0.22
    else:
        # 点数很多，最大旋转角度
        plt.setp(ax.get_xticklabels(), rotation=60, ha='right', fontsize=8)
        bottom_margin = 0.25

        # 每隔一个标签隐藏
        for i, label in enumerate(ax.get_xticklabels()):
            if i % 2 != 0:
                label.set_visible(False)

    # 调整底部边距
    plt.subplots_adjust(bottom=bottom_margin)

    # 设置Y轴范围和刻度
    max_rate = max(df['wifi发送/下载速率'].max(), df['wifi接收/上传速率'].max())
    ax.set_ylim(-1, max_rate + 3)
    ax.set_yticks(np.arange(0, max_rate + 2, 1))
    ax.set_yticklabels([f'{y:.0f}' for y in np.arange(0, max_rate + 2, 1)], fontsize=10)

    # 添加网格线
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5, axis='y')

    # 添加参考线
    ax.axhline(y=5, color='gray', linestyle=':', alpha=0.7, linewidth=1.5)

    # 添加背景色
    colors = ['#F8F9FA', '#E9ECEF', '#F8F9FA', '#E9ECEF']
    for i, color in enumerate(colors[:len(df)]):
        ax.axvspan(i - 0.2, i + 0.2, alpha=0.3, color=color, zorder=0)

    # 从Excel中提取测试信息
    try:
        tester = df_raw.iloc[0, 0] if not pd.isna(df_raw.iloc[0, 0]) else "未知"
        wifi_card = df_raw.iloc[0, 5] if not pd.isna(df_raw.iloc[0, 5]) else "未知"
        # title_info = f'WiFi漫游测试：下载/上传速率变化曲线\n | 网卡: {wifi_card}'
        title_info = f'WiFi漫游测试：下载/上传速率变化曲线'
    except:
        title_info = 'WiFi漫游测试：下载/上传速率变化曲线'

    # 设置标题
    ax.set_title(title_info, fontsize=16, fontweight='bold', pad=25)
    ax.set_ylabel('速率 (Mbps)', fontsize=13, fontweight='bold', labelpad=10)
    ax.set_xlabel('漫游路径', fontsize=13, fontweight='bold', labelpad=15)

    # 添加图例
    ax.legend(loc='upper right', fontsize=12, framealpha=0.95, edgecolor='black',
              fancybox=True, shadow=True)

    # 添加统计信息
    avg_download = df['wifi发送/下载速率'].mean()
    avg_upload = df['wifi接收/上传速率'].mean()
    total_time = df['移动时间'].sum()

    # stats_text = f'统计摘要\n'
    stats_text = f'平均下载: {avg_download:.2f} Mbps\n'
    stats_text += f'平均上传: {avg_upload:.2f} Mbps'
    # stats_text += f'总移动时间: {total_time:.1f}秒'

    ax.text(0.99, 1.12, stats_text, transform=ax.transAxes, ha='right', va='top', fontsize=11,
            bbox=dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', alpha=0.95,
                      edgecolor='#1976D2', linewidth=2),
            linespacing=1.6)

    # plt.subplots_adjust(bottom=0.18)

    # ==================== 保存第一个图表 ====================
    # 保存为PNG格式（高清）
    chart1_png = f'{file_path.replace(".xls", ".png")}'
    plt.savefig(chart1_png, dpi=300, bbox_inches='tight', facecolor='white')
    print2(f"速率曲线图已保存: {chart1_png}")