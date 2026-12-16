"""Eurostat air transport statistics: passengers by country and by airport, 1993 onwards.

Uses Eurostat's dissemination API (JSON-stat), which needs no key. Reuse is allowed with
acknowledgement (https://ec.europa.eu/eurostat/about-us/policies/copyright).

Datasets:
- avia_paoc: air passenger transport by reporting country (passengers carried, flights).
- avia_paoa: air passenger transport by main airport (passengers carried, flights).

"Passengers carried" at an airport counts arrivals plus departures, with transfer passengers
counted at each airport they pass through.
"""

from __future__ import annotations

from urllib.parse import urlencode

import pandas as pd

from .http import Fetcher

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"


def jsonstat_to_frame(payload: dict) -> pd.DataFrame:
    """Flatten a JSON-stat 2.0 dataset into one row per observed value, with codes and labels."""
    if "error" in payload:
        raise RuntimeError(f"Eurostat error: {payload['error']}")
    dims = payload["id"]
    sizes = payload["size"]
    codes: list[list[str]] = []
    for dim in dims:
        index = payload["dimension"][dim]["category"]["index"]
        ordered = sorted(index, key=index.get) if isinstance(index, dict) else list(index)
        codes.append(ordered)
    values = payload["value"]
    if isinstance(values, list):
        values = {str(i): v for i, v in enumerate(values) if v is not None}
    strides = [1] * len(sizes)
    for i in range(len(sizes) - 2, -1, -1):
        strides[i] = strides[i + 1] * sizes[i + 1]
    rows = []
    for flat, value in values.items():
        flat = int(flat)
        row = {}
        for dim, stride, size, dim_codes in zip(dims, strides, sizes, codes, strict=True):
            row[dim] = dim_codes[(flat // stride) % size]
        row["value"] = float(value)
        rows.append(row)
    out = pd.DataFrame(rows, columns=[*dims, "value"])
    for dim in dims:
        labels = payload["dimension"][dim]["category"].get("label", {})
        if dim not in {"time", "freq", "unit"} and len(set(out[dim])) > 1:
            out[f"{dim}_label"] = out[dim].map(labels)
    return out


def dataset(fetcher: Fetcher, code: str, filters: dict, refresh: bool = False) -> pd.DataFrame:
    params = [("format", "JSON"), ("lang", "EN")]
    for key, value in filters.items():
        params.extend((key, v) for v in (value if isinstance(value, list) else [value]))
    return jsonstat_to_frame(fetcher.get_json(f"{API}/{code}?{urlencode(params)}", refresh))


def country_passengers(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Passengers carried by reporting country: total, domestic and international, 1993 onwards."""
    frames = []
    for cov in ("TOTAL", "NAT", "INTL"):
        df = dataset(
            fetcher,
            "avia_paoc",
            {
                "freq": "A",
                "unit": "PAS",
                "tra_meas": "PAS_CRD",
                "tra_cov": cov,
                "schedule": "TOTAL",
            },
            refresh,
        )
        df["coverage"] = {"TOTAL": "total", "NAT": "domestic", "INTL": "international"}[cov]
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    out = out.rename(
        columns={"geo": "geo_code", "geo_label": "geo", "time": "year", "value": "passengers"}
    )
    out["year"] = out["year"].astype(int)
    return out[["geo_code", "geo", "coverage", "year", "passengers"]].sort_values(
        ["geo_code", "coverage", "year"]
    )


def airport_traffic(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Passengers carried and commercial passenger flights at each main airport, 1993 onwards."""
    frames = []
    for unit, meas, name in (("PAS", "PAS_CRD", "passengers"), ("FLIGHT", "CAF_PAS", "flights")):
        df = dataset(
            fetcher,
            "avia_paoa",
            {"freq": "A", "unit": unit, "tra_meas": meas, "tra_cov": "TOTAL", "schedule": "TOTAL"},
            refresh,
        )
        df = df.rename(columns={"value": name})[["rep_airp", "rep_airp_label", "time", name]]
        frames.append(df.set_index(["rep_airp", "rep_airp_label", "time"]))
    out = pd.concat(frames, axis=1).reset_index()
    out = out.rename(
        columns={"rep_airp": "airport_code", "rep_airp_label": "airport", "time": "year"}
    )
    out["country_code"] = out["airport_code"].str.split("_").str[0]
    out["icao"] = out["airport_code"].str.split("_").str[1]
    out["airport"] = out["airport"].str.replace(r"\s+airport$", "", regex=True).str.title()
    out["year"] = out["year"].astype(int)
    cols = ["airport_code", "icao", "country_code", "airport", "year", "passengers", "flights"]
    return out[cols].sort_values(["airport_code", "year"]).reset_index(drop=True)
