# coding=utf-8
"""无机器人测试辅助：跳过移动，仍可按地图点位名模拟多点。"""

from __future__ import annotations

from typing import Iterable, List, Optional


def is_skip_robot_enabled(value) -> bool:
    """解析 skip_robot 开关：1/true/yes/on 视为开启。"""
    text = str(value or '').strip().lower()
    return text in {'1', 'true', 'yes', 'on', 'y'}


def normalize_skip_point(value, default='工位点') -> str:
    text = str(value or '').strip()
    return text or default


def build_fake_poi_dicts(names: Iterable[str]) -> List[dict]:
    """构造与 oper_robot.get_poi_by_names 同结构的假点位。"""
    pois = []
    for name in names or []:
        display = str(name or '').strip()
        if not display:
            continue
        pois.append({
            'metadata': {'display_name': display},
            'pose': {'x': 0.0, 'y': 0.0, 'z': 0.0},
        })
    return pois


def _as_name_list(value) -> List[str]:
    if not value:
        return []
    if isinstance(value, str):
        text = value.strip()
        return [text] if text else []
    return [str(v).strip() for v in value if str(v).strip()]


def resolve_skip_robot_poi_lists(
    point_name: str,
    room=None,
    distance=None,
    circle=None,
    roaming=None,
):
    """优先沿用界面点位清单做多点模拟；全空时才回退到单个固定点。"""
    room_l = _as_name_list(room)
    distance_l = _as_name_list(distance)
    circle_l = _as_name_list(circle)
    roaming_l = _as_name_list(roaming)
    fallback = normalize_skip_point(point_name)
    if room_l or distance_l or circle_l:
        return {
            'mode': 'simulate_map_pois',
            'room_test_pois': room_l,
            'distance_test_pois': distance_l,
            'circle_test_pois': circle_l,
            'roaming_test_pois': roaming_l or [fallback],
        }
    return {
        'mode': 'single_point',
        'room_test_pois': [],
        'distance_test_pois': [fallback],
        'circle_test_pois': [],
        'roaming_test_pois': [fallback],
    }


def count_skip_robot_pois(mapping: dict) -> int:
    return (
        len(mapping.get('room_test_pois') or [])
        + len(mapping.get('distance_test_pois') or [])
        + len(mapping.get('circle_test_pois') or [])
    )
