"""Téléchargement idempotent des données ouvertes StatsBomb, avec manifeste de provenance."""

from __future__ import annotations

import gzip
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from . import config


def _session() -> requests.Session:
    session = requests.Session()
    reprise = Retry(total=6, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504))
    session.mount("https://", HTTPAdapter(max_retries=reprise, pool_maxsize=16))
    return session


def lire(chemin_relatif: str):
    """Relit un fichier brut déjà téléchargé."""
    with gzip.open(config.RAW / f"{chemin_relatif}.gz", "rt", encoding="utf-8") as f:
        return json.load(f)


def telecharger(session: requests.Session, chemin_relatif: str) -> tuple[str, int, str]:
    """Télécharge un fichier s'il manque ; renvoie (chemin, taille, empreinte du contenu).

    L'écriture passe par un fichier temporaire : une coupure ne laisse jamais derrière
    elle un fichier tronqué que l'exécution suivante prendrait pour bon.
    """
    cible = config.RAW / f"{chemin_relatif}.gz"
    if cible.exists():
        contenu = gzip.decompress(cible.read_bytes())
    else:
        reponse = session.get(f"{config.URL_BASE}/{chemin_relatif}", timeout=60)
        reponse.raise_for_status()
        contenu = reponse.content
        json.loads(contenu)
        cible.parent.mkdir(parents=True, exist_ok=True)
        provisoire = cible.with_suffix(".tmp")
        provisoire.write_bytes(gzip.compress(contenu, compresslevel=4, mtime=0))
        provisoire.replace(cible)
    return chemin_relatif, len(contenu), hashlib.sha256(contenu).hexdigest()


def collecter(fils: int = 12) -> dict:
    """Calendriers puis événements de tous les matchs du périmètre."""
    session = _session()
    calendriers = [f"matches/{c}/{s}.json" for c, s in config.PERIMETRE]
    with ThreadPoolExecutor(fils) as pool:
        lignes = list(pool.map(lambda c: telecharger(session, c), calendriers))
        matchs = sorted({m["match_id"] for c in calendriers for m in lire(c)})
        lignes += pool.map(lambda m: telecharger(session, f"events/{m}.json"), matchs)
    manifeste = {
        "source": "https://github.com/statsbomb/open-data",
        "commit": config.COMMIT_STATSBOMB,
        "recupere_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "matchs": len(matchs),
        "octets": sum(t for _, t, _ in lignes),
        # Une seule empreinte pour l'ensemble : celle des empreintes triées.
        "sha256_ensemble": hashlib.sha256(
            "".join(f"{c}{h}" for c, _, h in sorted(lignes)).encode()).hexdigest(),
    }
    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    (config.PROCESSED / "manifeste.json").write_text(
        json.dumps(manifeste, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifeste


if __name__ == "__main__":
    print(json.dumps(collecter(), indent=2))
