"""Regression checks for the frozen sequence, split integrity and score accounting."""

import unittest
import numpy as np
import pandas as pd
from audit_benchmark import columns, metrics, summarize, splits, reference


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = pd.read_csv("data/phases.csv")
        cls.h = cls.d.hidden.astype(bool)
        cls.p = pd.read_csv("reports/predictions.csv")
        cls.roles = pd.read_csv("reports/roles.csv")

    def test_sequence(self):
        s = pd.read_csv("evidence/cycles.csv")
        d = self.d
        for x, y in [
            (d.cycle, s.cycle),
            (d.run, s.run),
            (self.h, s.H),
            (d.exit49, s.exit_or_end == 49),
        ]:
            np.testing.assert_array_equal(x, y)
        np.testing.assert_allclose(d.EPS1_B - d.EPS1_A, s.dW, atol=1e-8)
        np.testing.assert_allclose(d.FS1_B - d.FS1_A, s.dQ, atol=1e-8)

    def test_frozen_rule(self):
        d = self.d
        delta = abs(d.EPS1_B - d.EPS1_A)
        joint = (delta / d.EPS1_A < 0.00373) & (d.FS1_B - d.FS1_A > 1.04)
        np.testing.assert_array_equal(joint, self.h)
        self.assertEqual(joint.sum(), 240)
        self.assertAlmostEqual(delta[~joint].min() - delta[joint].max(), 302.285, 3)
        self.assertAlmostEqual(delta[joint].median(), 0.944, 3)

    def test_confound(self):
        d = self.d
        self.assertEqual(
            d.groupby("cooler").hidden.sum().to_dict(), {3: 240, 20: 0, 100: 0}
        )
        self.assertEqual(d.run.nunique(), 194)
        self.assertEqual(d.run[self.h].nunique(), 39)
        self.assertEqual(d.exit49.sum(), 227)

    def test_allowlist(self):
        self.assertEqual(columns("power"), ["EPS1_A", "EPS1_B"])
        self.assertEqual(len(set(columns("full"))), 28)
        self.assertFalse(
            set(columns("full")) & {"cooler", "hidden", "cycle", "acc", "run", "exit49"}
        )

    def test_partitions(self):
        for scheme, fold, te in splits(self.d, 23091):
            g = self.roles.query("split==@scheme and fold==@fold")
            a, b = reference(self.d, te, 23091)
            for role, ids in [("fit", a), ("calibrate", b), ("test", te)]:
                np.testing.assert_array_equal(g.cycle[g.role == role], ids + 1)
            self.assertFalse(set(self.d.run[a]) & set(self.d.run[b]))
            self.assertEqual(self.h[np.r_[a, b]].sum(), 0)
            if scheme == "cooler":
                self.assertFalse(
                    set(self.d.cooler[te]) & set(self.d.cooler[np.r_[a, b]])
                )
            else:
                self.assertTrue(set(self.d.run[te]) & set(self.d.run[a]))
            pred = self.p.query("split==@scheme and fold==@fold")
            np.testing.assert_array_equal(np.unique(pred.cycle), te + 1)

    def test_scores(self):
        keys = ["split", "view", "model"]
        self.assertEqual(len(self.p.groupby(keys)), 12)
        for _, g in self.p.groupby(keys):
            np.testing.assert_array_equal(np.sort(g.cycle), self.d.cycle)
            np.testing.assert_array_equal(
                g.hidden, self.d.hidden.to_numpy()[g.cycle - 1]
            )
        np.testing.assert_array_equal(self.p.alarm, self.p.score > self.p.limit)
        pd.testing.assert_frame_equal(
            summarize(self.p, keys),
            pd.read_csv("reports/metrics.csv").drop(columns="seed"),
        )

    def test_absent_class(self):
        result = metrics(pd.DataFrame(dict(hidden=[0, 0], alarm=[0, 0])))
        self.assertTrue(
            np.isnan(result["recall"])
            and np.isnan(result["precision"])
            and np.isnan(result["fnr"])
        )
        self.assertEqual(result["far"], 0)


if __name__ == "__main__":
    unittest.main()
