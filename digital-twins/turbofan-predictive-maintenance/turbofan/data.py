"""Download and load C-MAPSS, the turbofan degradation data simulated by NASA."""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"

SETTINGS = ["altitude", "mach", "throttle"]
# The 14 sensors that change in FD001. The other seven are constant with one flight condition.
SENSORS = {
    "s2": ("T24", "LPC outlet temperature", "°R", "Low-pressure compressor"),
    "s3": ("T30", "HPC outlet temperature", "°R", "High-pressure compressor"),
    "s4": ("T50", "LPT outlet temperature", "°R", "Low-pressure turbine"),
    "s7": ("P30", "HPC outlet pressure", "psia", "High-pressure compressor"),
    "s8": ("Nf", "Fan speed", "rpm", "Fan"),
    "s9": ("Nc", "Core speed", "rpm", "Core shaft"),
    "s11": ("Ps30", "HPC outlet static pressure", "psia", "High-pressure compressor"),
    "s12": ("phi", "Fuel flow over Ps30", "pps/psi", "Combustor"),
    "s13": ("NRf", "Corrected fan speed", "rpm", "Fan"),
    "s14": ("NRc", "Corrected core speed", "rpm", "Core shaft"),
    "s15": ("BPR", "Bypass ratio", "", "Fan"),
    "s17": ("htBleed", "Bleed enthalpy", "", "High-pressure compressor"),
    "s20": ("W31", "HPT coolant bleed", "lbm/s", "High-pressure turbine"),
    "s21": ("W32", "LPT coolant bleed", "lbm/s", "Low-pressure turbine"),
}
SENSOR_NAMES = list(SENSORS)
COLUMNS = ["unit", "cycle", *SETTINGS, *(f"s{i}" for i in range(1, 22))]


def download() -> None:
    """Fetch the archive from NASA the first time and keep only the text files."""
    if (DATA / "train_FD001.txt").exists():
        return
    print(f"Downloading {URL}")
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=180) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    DATA.mkdir(exist_ok=True)
    for name in archive.namelist():
        if name.endswith(".txt"):
            (DATA / Path(name).name).write_bytes(archive.read(name))


def load(subset: str, part: str = "train") -> pd.DataFrame:
    """One row per flight cycle. Training engines run to failure, so their RUL is known."""
    download()
    table = pd.read_csv(DATA / f"{part}_{subset}.txt", sep=r"\s+", header=None, names=COLUMNS)
    table = table.sort_values(["unit", "cycle"], ignore_index=True)
    if part == "train":
        table["rul"] = table.groupby("unit")["cycle"].transform("max") - table["cycle"]
    return table


def load_test_rul(subset: str) -> pd.Series:
    """Cycles left after the last record of each test engine, in engine order."""
    download()
    return pd.read_csv(DATA / f"RUL_{subset}.txt", header=None).iloc[:, 0]


def flight_regime(table: pd.DataFrame) -> pd.Series:
    """FD002 mixes six flight conditions. Rounding the settings removes their small noise."""
    return table[SETTINGS].round(0).astype(int).astype(str).agg("/".join, axis=1)
