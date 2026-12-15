#!/usr/bin/env python3
"""Prepare aircraft samples and score the DC3 soluble-vapour benchmark."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime, timedelta, timezone
from itertools import islice
import json
import math
from pathlib import Path
import re
from statistics import fmean
import sys


HERE = Path(__file__).resolve().parent
TARGETS = HERE.parent / "docs" / "bela-2016-dc3-vapor-targets.csv"
INPUTS = HERE / "inputs"
SPECIES = ("H2O2", "HNO3")
SAMPLE_FIELDS = (
    "run", "case", "aircraft", "time_utc", "species", "gas_ppbv", "n_butane_ppbv",
    "total_water_g_kg", "latitude_deg", "longitude_deg", "altitude_m",
)
MEASUREMENT_FIELDS = (
    "run", "case", "species", "scavenging_pct", "inflow_mean_ratio", "outflow_mean_ratio",
    "outflow_gas_ppbv", "n_butane_depletion_pct", "inflow_samples", "outflow_samples",
    "reference_inflow_samples", "reference_outflow_samples",
)
SCORE_FIELDS = (
    "run", "case", "species", "observed_scavenging_pct", "reported_uncertainty_pp",
    "scavenging_pct", "model_uncertainty_pp", "error_pp", "absolute_error_pp",
    "published_scavenging_pct", "published_uncertainty_pp", "within_published_band",
    "observed_outflow_ppbv", "observed_outflow_sd_ppbv",
    "outflow_gas_ppbv", "outflow_error_ppbv", "matched_n_butane_depletion_pct",
    "modeled_n_butane_depletion_pct", "matched_n_butane_error_pp",
)


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        yield from csv.DictReader(stream)


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def utc(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.utcoffset() != timedelta(0):
        raise ValueError(f"expected an explicit UTC timestamp, received {text!r}")
    return value


def optional_number(raw):
    if raw is None or not raw.strip():
        return None
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError(f"non-finite number {raw!r}")
    return value


def icartt_header(stream):
    nheader, ffi = map(int, next(csv.reader([stream.readline()])))
    if ffi != 1001:
        raise ValueError("expected an ICARTT FFI 1001 file")
    header = list(islice(stream, nheader - 1))
    labels = next(csv.reader([header[-1]], skipinitialspace=True))
    labels = [label.strip() for label in labels]
    variables = int(header[8])
    scales = [float(field) for field in next(csv.reader([header[9]]))]
    missing = [float(field) for field in next(csv.reader([header[10]]))]
    if len(labels) != variables + 1 or len(scales) != variables or len(missing) != variables:
        raise ValueError("ICARTT header dimensions do not agree")
    if len(set(labels)) != len(labels):
        raise ValueError("ICARTT header contains repeated column labels")
    year, month, day = map(int, header[5].replace(",", " ").split()[:3])
    origin = datetime(year, month, day, tzinfo=timezone.utc)
    censored = {
        float(match.group(1))
        for text in header
        if (match := re.match(r"\s*(?:U|L)LOD_FLAG\s*:\s*([-+\d.eE]+)", text, re.IGNORECASE))
    }
    definitions = [header[7].strip(), *(text.strip() for text in header[11:11 + variables])]
    return labels, origin, [1.0, *scales], [None, *missing], censored, definitions


def list_columns(path):
    with path.open(encoding="utf-8-sig") as stream:
        labels, _, _, _, _, definitions = icartt_header(stream)
    for label, definition in zip(labels, definitions):
        print(f"{label}\t{definition}")


def column_binding(spec, labels):
    column, separator, scale = spec.partition("=")
    if column not in labels:
        raise ValueError(f"unknown ICARTT column {column!r}. Run the columns command first.")
    factor = float(scale) if separator else 1.0
    if not math.isfinite(factor) or factor <= 0:
        raise ValueError(f"invalid unit conversion in column binding {spec!r}")
    return labels.index(column), factor


def extract(args):
    with args.ict.open(encoding="utf-8-sig") as stream:
        labels, origin, scales, missing, censored, _ = icartt_header(stream)
        time_col = column_binding(args.time or labels[0], labels)
        field_specs = {
            "gas_ppbv": args.gas, "n_butane_ppbv": args.tracer,
            "latitude_deg": args.latitude, "longitude_deg": args.longitude, "altitude_m": args.altitude,
        }
        fields = {key: column_binding(spec, labels) for key, spec in field_specs.items() if spec}
        water = [column_binding(spec, labels) for spec in args.water]
        density = column_binding(args.dry_air_density, labels) if args.dry_air_density else None

        def rows():
            for line in csv.reader(stream, skipinitialspace=True):
                if not line or all(not cell.strip() for cell in line):
                    continue
                if len(line) != len(labels):
                    raise ValueError("ICARTT data row has a different length from the header")

                def value(binding):
                    index, factor = binding
                    raw = optional_number(line[index])
                    if raw is None or raw == missing[index] or raw in censored:
                        return None
                    return raw * scales[index] * factor

                seconds = value(time_col)
                if seconds is None or seconds < 0:
                    raise ValueError("expected a valid nonnegative ICARTT UTC time in seconds")
                timestamp = (origin + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")
                components = [value(binding) for binding in water]
                total_water = sum(components) if all(item is not None and item >= 0 for item in components) else None
                dry_air = value(density) if density is not None else 1.0
                water_mixing_ratio = total_water / dry_air if total_water is not None and dry_air and dry_air > 0 else None
                yield {
                    "run": "observed", "case": args.case, "aircraft": args.aircraft,
                    "species": args.species, "time_utc": timestamp, "total_water_g_kg": water_mixing_ratio,
                    **{field: value(binding) for field, binding in fields.items()},
                }

        write_csv(args.output, rows(), SAMPLE_FIELDS)


def indexed_windows():
    index = defaultdict(list)
    for row in read_csv(INPUTS / "flight_windows.csv"):
        start, end = utc(row["start_utc"]), utc(row["end_utc"])
        for species in row["species"].split("|"):
            index[row["case"], row["aircraft"], species].append((start, end, row["role"]))
    return index


def read_samples(paths, cases):
    runs = defaultdict(dict)
    for path in paths:
        has_rows = False
        for row in read_csv(path):
            has_rows = True
            samples = runs[row["run"]]
            if cases and row["case"] not in cases:
                continue
            identity = (row["case"], row["aircraft"], row["species"], utc(row["time_utc"]))
            if identity in samples:
                raise ValueError(f"duplicate sample for {row['run']}: {identity}")
            samples[identity] = (
                optional_number(row["gas_ppbv"]), optional_number(row["n_butane_ppbv"]),
                optional_number(row.get("total_water_g_kg")),
            )
        if not has_rows:
            raise ValueError(f"no aircraft samples in {path}")
    return runs


def usable(sample):
    gas, tracer, _ = sample
    return gas is not None and gas >= 0 and tracer is not None and tracer > 0


def measure(paths, cases):
    runs = read_samples(paths, cases)
    if "observed" not in runs:
        raise ValueError("measurement requires an observed sample file to set the flight and cloud mask")
    windows = indexed_windows()
    reference = defaultdict(list)
    for key, sample in sorted(runs["observed"].items()):
        case, aircraft, species, time = key
        _, _, water = sample
        if not usable(sample) or water is None or water < 0:
            continue
        for start, end, role in windows[case, aircraft, species]:
            if start <= time <= end and (water < 0.01) == (role == "inflow"):
                reference[case, species, role].append(key)

    if not reference:
        raise ValueError("no observed samples passed the flight windows and cloud mask")
    absent = set(cases or ()) - {case for case, _, _ in reference}
    if absent:
        raise ValueError(f"requested cases have no usable observations: {sorted(absent)}")
    results = []
    combinations = sorted({(case, species) for case, species, _ in reference})
    for case, species in combinations:
        reference_in = reference[case, species, "inflow"]
        reference_out = reference[case, species, "outflow"]
        inlet, outlet = (
            [key for key in refs if all(key in run and usable(run[key]) for run in runs.values())]
            for refs in (reference_in, reference_out)
        )
        if not inlet or not outlet:
            raise ValueError(f"{case}/{species} has no shared, valid inflow or outflow samples")
        for name, samples in runs.items():
            in_ratio = fmean(samples[key][0] / samples[key][1] for key in inlet)
            if not in_ratio:
                raise ValueError(f"{case}/{species}/{name} has zero mean inflow gas-to-tracer ratio")
            out_ratio = fmean(samples[key][0] / samples[key][1] for key in outlet)
            results.append({
                "run": name, "case": case, "species": species,
                "scavenging_pct": 100 * (1 - out_ratio / in_ratio),
                "inflow_mean_ratio": in_ratio, "outflow_mean_ratio": out_ratio,
                "outflow_gas_ppbv": fmean(samples[key][0] for key in outlet),
                "n_butane_depletion_pct": 100 * (
                    1 - fmean(samples[key][1] for key in outlet) / fmean(samples[key][1] for key in inlet)
                ),
                "inflow_samples": len(inlet), "outflow_samples": len(outlet),
                "reference_inflow_samples": len(reference_in), "reference_outflow_samples": len(reference_out),
            })
    return results


def compare(paths, target_basis="published"):
    targets = {(r["case"], r["species"]): r for r in read_csv(TARGETS)}
    outflow = {(r["case"], r["species"]): r for r in read_csv(INPUTS / "observed_outflow.csv")}
    runs = defaultdict(dict)
    for path in paths:
        for row in read_csv(path):
            name = row["run"]
            key = (row["case"], row["species"])
            if key in runs[name] or key not in targets:
                raise ValueError(f"{name}: repeated or unrecognized target {key}")
            runs[name][key] = row
    matched_observations = runs.pop("observed", {})
    if not runs:
        raise ValueError("no model results to compare")

    scores = []
    common = set.intersection(*(set(cases) for cases in runs.values()))
    for name, cases in runs.items():
        for key, result in cases.items():
            case, species = key
            target = targets[key]
            published = float(target["observed_scavenging_pct"])
            band = float(target["reported_uncertainty_pp"])
            if target_basis == "matched" and key not in matched_observations:
                raise ValueError(f"{case}/{species}: missing matched observed result")
            matched = matched_observations.get(key, {}) if target_basis == "matched" else {}
            observed = float(matched["scavenging_pct"]) if matched else published
            computed = optional_number(result["scavenging_pct"])
            if computed is None:
                raise ValueError(f"{name}/{case}/{species}: missing scavenging_pct")
            error = computed - observed
            obs_gas = optional_number(
                matched.get("outflow_gas_ppbv") if matched else outflow.get(key, {}).get("observed_outflow_ppbv")
            )
            model_gas = optional_number(result.get("outflow_gas_ppbv"))
            obs_tracer = optional_number(matched.get("n_butane_depletion_pct"))
            model_tracer = optional_number(result.get("n_butane_depletion_pct"))
            scores.append({
                "run": name, "case": case, "species": species,
                "observed_scavenging_pct": observed, "reported_uncertainty_pp": None if matched else band,
                "scavenging_pct": computed, "model_uncertainty_pp": optional_number(result.get("model_uncertainty_pp")),
                "error_pp": error, "absolute_error_pp": abs(error),
                "published_scavenging_pct": published, "published_uncertainty_pp": band,
                "within_published_band": abs(computed - published) <= band,
                "observed_outflow_ppbv": obs_gas,
                "observed_outflow_sd_ppbv": None if matched else outflow.get(key, {}).get("observed_outflow_sd_ppbv"),
                "outflow_gas_ppbv": model_gas,
                "outflow_error_ppbv": model_gas - obs_gas if model_gas is not None and obs_gas is not None else None,
                "matched_n_butane_depletion_pct": obs_tracer, "modeled_n_butane_depletion_pct": model_tracer,
                "matched_n_butane_error_pp": (
                    model_tracer - obs_tracer if model_tracer is not None and obs_tracer is not None else None
                ),
            })

    summary = []
    for species in SPECIES:
        for scope in ("shared_cases", "shared_holdouts"):
            keys = {
                (case, gas) for case, gas in common if gas == species and
                (scope == "shared_cases" or case != "oklahoma")
            }
            for name in runs:
                errors = [row["error_pp"] for row in scores if row["run"] == name and
                          (row["case"], row["species"]) in keys]
                summary.append({
                    "run": name, "species": species, "scope": scope, "target_basis": target_basis,
                    "cases": sorted(case for case, _ in keys),
                    "mean_absolute_error_pp": fmean(map(abs, errors)) if errors else None,
                    "mean_signed_error_pp": fmean(errors) if errors else None,
                })
    return scores, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    columns = commands.add_parser("columns", help="list ICARTT columns and their header definitions")
    columns.add_argument("ict", type=Path)

    adapter = commands.add_parser("extract", help="normalize one ICARTT file and species into aircraft samples")
    adapter.add_argument("ict", type=Path)
    adapter.add_argument("output", type=Path)
    adapter.add_argument("--case", required=True)
    adapter.add_argument("--aircraft", choices=("DC8", "GV"), required=True)
    adapter.add_argument("--species", choices=SPECIES, required=True)
    adapter.add_argument("--gas", required=True, help="source column[=factor to ppbv]")
    adapter.add_argument("--tracer", required=True, help="n-butane column[=factor to ppbv]")
    adapter.add_argument("--water", nargs="+", required=True, help="total/component columns and optional unit factors")
    adapter.add_argument("--dry-air-density", help="density column[=factor to kg/m³] when water is in g/m³")
    adapter.add_argument("--time", help="sampling midpoint column in seconds, default first ICARTT column")
    adapter.add_argument("--latitude", help="latitude column in decimal degrees")
    adapter.add_argument("--longitude", help="longitude column in decimal degrees")
    adapter.add_argument("--altitude", help="source column[=factor to metres]")

    measurement = commands.add_parser("measure", help="reduce common observed and modeled aircraft samples")
    measurement.add_argument("samples", type=Path, nargs="+")
    measurement.add_argument("--case", action="append", help="restrict to a case, repeat for multiple")
    measurement.add_argument("--output", type=Path, required=True)

    score = commands.add_parser("compare", help="score modeled scavenging against published or matched observations")
    score.add_argument("results", type=Path, nargs="+")
    score.add_argument("--target", choices=("published", "matched"), default="published")
    score.add_argument("--output", type=Path, required=True, help="event-by-event score CSV")
    score.add_argument("--summary", type=Path, required=True, help="JSON scores on shared cases and holdouts")

    args = parser.parse_args()
    try:
        if args.command == "columns":
            list_columns(args.ict)
        elif args.command == "extract":
            extract(args)
        elif args.command == "measure":
            rows = measure(args.samples, args.case)
            write_csv(args.output, rows, MEASUREMENT_FIELDS)
        else:
            scores, summary = compare(args.results, args.target)
            write_csv(args.output, scores, SCORE_FIELDS)
            args.summary.write_text(json.dumps(summary, indent=2) + "\n")
    except (OSError, ValueError, IndexError, KeyError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
