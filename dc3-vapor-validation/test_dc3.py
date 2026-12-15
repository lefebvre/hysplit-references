"""Regression checks for ICARTT parsing, matched sampling and case scores."""

import argparse
from pathlib import Path
import tempfile
import unittest

from dc3 import SAMPLE_FIELDS, compare, extract, measure, read_csv, write_csv


HERE = Path(__file__).resolve().parent


class BenchmarkTests(unittest.TestCase):
    def test_icartt_scales_missing_censor_flags_and_utc_rollover(self):
        header = [
            "Originator", "Organization", "Synthetic ICARTT sample", "DC3", "1, 1",
            "2012, 5, 29, 2026, 12, 15", "0",
            "UTC_start, seconds", "5", "1, 0.1, 1, 1, 1", "-9999, -9999, -9999, -9999, -9999",
            "UTC_mid, seconds", "Peroxide, pptv", "Butane, ppbv", "Total_water, g/m3", "Density, kg/m3",
            "0", "1", "LLOD_FLAG: -8888", "UTC_start,UTC_mid,Peroxide,Butane,Total_water,Density",
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            ict = path / "sample.ict"
            ict.write_text(
                f"{len(header) + 1}, 1001\n" + "\n".join(header) + "\n"
                "86429,86430,1500,0.5,0.02,0.5\n"
                "86459,86460,-9999,0.5,0.02,0.5\n"
                "86489,86490,-8888,0.5,0.02,0.5\n"
            )
            output = path / "samples.csv"
            extract(argparse.Namespace(
                ict=ict, output=output, case="oklahoma", aircraft="GV", species="HNO3",
                gas="Peroxide=0.001", tracer="Butane", water=["Total_water"], dry_air_density="Density",
                time="UTC_mid", latitude=None, longitude=None, altitude=None,
            ))
            first, missing, censored = read_csv(output)
            self.assertEqual(first["time_utc"], "2012-05-30T00:00:30Z")
            self.assertAlmostEqual(float(first["gas_ppbv"]), 0.15)
            self.assertAlmostEqual(float(first["total_water_g_kg"]), 0.04)
            self.assertEqual(missing["gas_ppbv"], "")
            self.assertEqual(censored["gas_ppbv"], "")

    def test_sample_intersection_cloud_mask_and_mean_of_ratios(self):
        def sample(run, time, gas, tracer, cloud, aircraft="DC8"):
            return dict(
                run=run, case="oklahoma", aircraft=aircraft, time_utc=f"2012-05-29T{time}Z",
                species="H2O2", gas_ppbv=gas, n_butane_ppbv=tracer, total_water_g_kg=cloud,
            )

        observations = [
            sample("observed", "23:11:00", 2, 1, 0.0),
            sample("observed", "23:12:00", 9, 3, 0.0),
            sample("observed", "23:50:00", 0.4, 1, 0.02),
            sample("observed", "23:51:00", 2, 1, 0.02),  # absent from candidate
            sample("observed", "23:52:00", 3, 1, 0.0),   # cloud-free outflow
            sample("observed", "23:59:45", 9, 1, 0.02, "GV"),  # H2O2 outflow uses DC8
        ]
        model = [{**r, "run": "candidate", "gas_ppbv": 0.5 if r["time_utc"].endswith("23:50:00Z") else r["gas_ppbv"]}
                 for r in observations if not r["time_utc"].endswith("23:51:00Z")]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "samples.csv"
            write_csv(path, [*observations, *model], SAMPLE_FIELDS)
            observed, candidate = measure([path], ["oklahoma"])
            self.assertEqual(candidate["reference_outflow_samples"], 2)
            self.assertEqual(candidate["outflow_samples"], 1)
            self.assertEqual(candidate["inflow_mean_ratio"], 2.5)
            self.assertAlmostEqual(observed["scavenging_pct"], 84)
            self.assertAlmostEqual(candidate["scavenging_pct"], 80)
            write_csv(path, [observed, candidate], tuple(observed))
            scores, _ = compare([path], "matched")
            self.assertAlmostEqual(scores[0]["error_pp"], -4)
            self.assertEqual(scores[0]["published_scavenging_pct"], 86)
            self.assertIsNone(scores[0]["reported_uncertainty_pp"])

    def test_published_example_and_held_out_summary(self):
        scores, summary = compare([HERE / "example/bela2016_wrf_chem.csv"])
        result = next(r for r in scores if r["run"] == "WRF-Chem R0" and r["species"] == "H2O2")
        self.assertEqual(result["error_pp"], -6)
        self.assertAlmostEqual(result["outflow_error_ppbv"], 0.129)
        self.assertTrue(all(s["mean_absolute_error_pp"] is None for s in summary if s["scope"] == "shared_holdouts"))


if __name__ == "__main__":
    unittest.main()
