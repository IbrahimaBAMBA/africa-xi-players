"""Export du dataset en CSV, Parquet et JSON."""

from pathlib import Path
from typing import List, Dict, Any
import json
import csv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False
    logger.warning("pandas non installé : Parquet non disponible")


def export_json(data: List[Dict[str, Any]], output_path: Path) -> None:
    """Export en JSON avec indentation."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logger.info(f"✓ Exported {len(data)} records to {output_path}")


def export_csv(data: List[Dict[str, Any]], output_path: Path) -> None:
    """Export en CSV."""
    if not data:
        logger.warning("Aucune donnée à exporter")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(data[0].keys())
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    logger.info(f"✓ Exported {len(data)} records to {output_path}")


def export_parquet(data: List[Dict[str, Any]], output_path: Path) -> None:
    """Export en Parquet (requiert pandas + pyarrow)."""
    if not HAS_PANDAS:
        logger.warning("Pandas non disponible, Parquet non exporté")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(data)
    df.to_parquet(output_path, index=False, engine="pyarrow")
    logger.info(f"✓ Exported {len(data)} records to {output_path}")


def export_all(data: List[Dict[str, Any]], output_dir: str = "data") -> None:
    """Export en tous les formats."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    export_json(data, output_dir / "players.json")
    export_csv(data, output_dir / "players.csv")
    export_parquet(data, output_dir / "players.parquet")
