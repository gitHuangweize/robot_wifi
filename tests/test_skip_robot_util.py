# coding=utf-8
import unittest

from mylib.skip_robot_util import (
    build_fake_poi_dicts,
    count_skip_robot_pois,
    is_skip_robot_enabled,
    normalize_skip_point,
    resolve_skip_robot_poi_lists,
)


class SkipRobotUtilTest(unittest.TestCase):
    def test_is_skip_robot_enabled(self):
        self.assertTrue(is_skip_robot_enabled('1'))
        self.assertTrue(is_skip_robot_enabled('TRUE'))
        self.assertTrue(is_skip_robot_enabled('on'))
        self.assertFalse(is_skip_robot_enabled('0'))
        self.assertFalse(is_skip_robot_enabled(''))
        self.assertFalse(is_skip_robot_enabled(None))

    def test_normalize_skip_point(self):
        self.assertEqual(normalize_skip_point(' 工位点A '), '工位点A')
        self.assertEqual(normalize_skip_point(''), '工位点')
        self.assertEqual(normalize_skip_point(None, default='desk'), 'desk')

    def test_build_fake_poi_dicts(self):
        pois = build_fake_poi_dicts(['A', '', 'B'])
        self.assertEqual(len(pois), 2)
        self.assertEqual(pois[0]['metadata']['display_name'], 'A')
        self.assertEqual(pois[1]['metadata']['display_name'], 'B')
        self.assertEqual(pois[0]['pose']['x'], 0.0)

    def test_resolve_keeps_map_poi_lists(self):
        mapping = resolve_skip_robot_poi_lists(
            '工位点',
            room=['A1', 'A2'],
            distance=['D1'],
            circle=[],
        )
        self.assertEqual(mapping['mode'], 'simulate_map_pois')
        self.assertEqual(mapping['room_test_pois'], ['A1', 'A2'])
        self.assertEqual(mapping['distance_test_pois'], ['D1'])
        self.assertEqual(mapping['circle_test_pois'], [])
        self.assertEqual(count_skip_robot_pois(mapping), 3)

    def test_resolve_fallback_single_point(self):
        mapping = resolve_skip_robot_poi_lists(' 工位1 ')
        self.assertEqual(mapping['mode'], 'single_point')
        self.assertEqual(mapping['room_test_pois'], [])
        self.assertEqual(mapping['circle_test_pois'], [])
        self.assertEqual(mapping['distance_test_pois'], ['工位1'])
        self.assertEqual(mapping['roaming_test_pois'], ['工位1'])


if __name__ == '__main__':
    unittest.main()
