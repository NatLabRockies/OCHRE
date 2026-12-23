"""Unit tests for time index helpers in schedule.py."""

import datetime as dt
import unittest

import numpy as np
import pandas as pd

from ochre.utils.schedule import set_annual_index


class TestSetAnnualIndex(unittest.TestCase):
    def test_hourly_with_offset(self):
        df = pd.DataFrame({"x": np.arange(8760)})
        out = set_annual_index(df, 2019, offset=dt.timedelta(minutes=30))
        self.assertEqual(out.index[0], pd.Timestamp("2019-01-01 00:30"))
        self.assertEqual(out.index[-1], pd.Timestamp("2019-12-31 23:30"))

    def test_offset_wraps_into_same_year(self):
        # 15-minute annual data shifted by 30 minutes: the last two time steps
        # (2019-12-31 23:30 and 23:45, plus 30 min) cross into 2020 and should
        # wrap back to the start of 2019
        df = pd.DataFrame({"x": np.arange(8760 * 4)})
        out = set_annual_index(df, 2019, offset=dt.timedelta(minutes=30))
        self.assertEqual(len(out), 8760 * 4)
        self.assertTrue(out.index.is_monotonic_increasing)
        self.assertTrue((out.index.year == 2019).all())
        self.assertEqual(out.index[0], pd.Timestamp("2019-01-01 00:00"))
        self.assertEqual(out.index[-1], pd.Timestamp("2019-12-31 23:45"))
        # the wrapped values are the last two rows of the input data
        self.assertListEqual(list(out["x"].iloc[:3]), [8760 * 4 - 2, 8760 * 4 - 1, 0])
