import unittest
import pandas as pd
from analysis import clean, subset, ranking, tags


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.raw = pd.read_csv('demo.csv')
        self.data, _ = clean(self.raw)

    def test_repeat_load(self):
        doubled, n = clean(pd.concat([self.raw, self.raw]))
        self.assertEqual(n, 240)
        pd.testing.assert_frame_equal(doubled, self.data)
        pd.testing.assert_frame_equal(ranking(doubled)[0], ranking(self.data)[0])

    def test_missing_fields(self):
        with self.assertRaises(ValueError):
            clean(self.raw.drop(columns='artist'))

    def test_boundary(self):
        frame = self.data.head(4).assign(popularity=[51, 51, 50, 60],
            speechiness=[.33, .66, .5, .5], danceability=[.3, .3, .3, .2])
        self.assertEqual(list(subset(frame).index), [0, 1])

    def test_multi_genre(self):
        self.assertEqual(len(tags(self.data.head(1).assign(genre='pop, rock, pop'))), 2)

    def test_scores(self):
        frame = self.data.head(4).assign(artist=['A','A','B','B'],
            year=[2000,2000,2000,2001], popularity=[50,50,80,90])
        summary, annual = ranking(frame)
        self.assertAlmostEqual(summary.loc['B','Score'], (71+93)/2)
        self.assertAlmostEqual(summary.loc['A','Score'], 65)
