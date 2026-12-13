"""pytest's --basetemp (pyproject.toml) sits in .cache/, which only scripts/env.sh creates; make it here."""
import pathlib

(pathlib.Path(__file__).resolve().parents[1] / ".cache").mkdir(exist_ok=True)
