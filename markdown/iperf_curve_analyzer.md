# iperf 测速曲线分析

## 用途
这个脚本用于分析 `iperf` 的 interval JSON 数据，生成：

- 按时间的测速曲线 `png`
- 逐 interval 明细 `csv`
- 掉坑/恢复摘要 `txt`

适合观察测速过程中是否存在明显的掉坑和爬坡现象。

项目内 GUI 开启“保存iperf JSON”后，会基于现有打流文本结果额外生成结构化 JSON sidecar；这个脚本可以直接分析这些 JSON。

## 推荐 iperf3 参数
单方向：

```bash
iperf3 -c <server_ip> -t 60 -i 1 --json > client_result.json
```

反向下载：

```bash
iperf3 -c <server_ip> -t 60 -i 1 -R --json > client_result_rx.json
```

双向分开分析时，建议分别保留两份 JSON。

## 用法

```bash
python iperf_curve_analyzer.py --input client_result.json
```

指定标题和输出目录：

```bash
python iperf_curve_analyzer.py \
  --input client_result.json \
  --title "漫游段 A->B" \
  --output-dir report/curves
```

双文件分别标记方向：

```bash
python iperf_curve_analyzer.py \
  --input upload.json download.json \
  --direction bidir \
  --title "双向测速曲线"
```

批量分析一个目录下的全部 JSON：

```bash
python iperf_curve_analyzer.py \
  --input-dir report/HG5071V-BE96/iperf_json_point_260522_101500 \
  --output-dir report/HG5071V-BE96/iperf_json_point_260522_101500
```

## 输出
- `*_curve.csv`: 时间序列原始数据
- `*_curve.png`: 曲线图
- `*_summary.txt`: 统计和掉坑摘要
- `*_summary.csv`: 批量分析总表
- `*_abnormal.csv`: 仅异常样本

## 当前判定规则
- 掉坑：速率低于全程中位数的 `70%`，且连续至少 `2` 个点
- 恢复：速率回到中位数的 `90%` 以上，且后续 `3` 个点波动不超过 `8%`

这些阈值都可以通过命令行参数覆盖。
