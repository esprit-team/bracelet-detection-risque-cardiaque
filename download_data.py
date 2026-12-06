"""Télécharge les données du projet depuis PhysioNet dans data/raw/.

Fichiers récupérés (CSV uniquement, sans les signaux ECG bruts) :
  - PTB-XL v1.0.3   : ptbxl_database.csv, scp_statements.csv
  - PTB-XL+ v1.0.1  : 12sl_features.csv, feature_description.csv

Chaque fichier est vérifié par son empreinte SHA-256. Un fichier déjà présent
et valide n'est pas retéléchargé.

Utilisation :
    python download_data.py            # télécharge les fichiers manquants
    python download_data.py --force    # retélécharge tout
    python download_data.py --dest autre/dossier

Licence des données : Creative Commons Attribution 4.0 (CC BY 4.0).
Sources :
  - https://physionet.org/content/ptb-xl/1.0.3/
  - https://physionet.org/content/ptb-xl-plus/1.0.1/
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

DOSSIER_PAR_DEFAUT = Path(__file__).resolve().parent / "data" / "raw"
TENTATIVES_MAX = 3
TAILLE_BLOC = 1024 * 1024  # 1 Mo


@dataclass(frozen=True)
class FichierDonnees:
    nom: str
    url: str
    sha256: str
    taille: int  # en octets


FICHIERS: tuple[FichierDonnees, ...] = (
    FichierDonnees(
        nom="ptbxl_database.csv",
        url="https://physionet.org/files/ptb-xl/1.0.3/ptbxl_database.csv",
        sha256="7600de9c1b27d181d850b3c6038a35d7c3ddb6bb33b702e3a20252a6859d216b",
        taille=6_594_879,
    ),
    FichierDonnees(
        nom="scp_statements.csv",
        url="https://physionet.org/files/ptb-xl/1.0.3/scp_statements.csv",
        sha256="ad05b0b1fcae83bb1230755ad9cfc7c96f303feddc08a4a9ad5bdc9ca63bac8f",
        taille=9_720,
    ),
    FichierDonnees(
        nom="12sl_features.csv",
        url="https://physionet.org/files/ptb-xl-plus/1.0.1/features/12sl_features.csv",
        sha256="cd805ec672c305d0d5079bb87c83d629b91cf3534ce18d3717a960998d5e8b29",
        taille=93_203_750,
    ),
    FichierDonnees(
        nom="feature_description.csv",
        url="https://physionet.org/files/ptb-xl-plus/1.0.1/features/feature_description.csv",
        sha256="5d8358c3b1ec7315adadc4b6dfe9f25a6f9a7c1a870e8ccb911bc59c662eed3b",
        taille=18_772,
    ),
)


def sha256_fichier(chemin: Path) -> str:
    """Calcule l'empreinte SHA-256 d'un fichier, bloc par bloc."""
    empreinte = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(TAILLE_BLOC), b""):
            empreinte.update(bloc)
    return empreinte.hexdigest()


def fichier_valide(chemin: Path, attendu: FichierDonnees) -> bool:
    """Vrai si le fichier existe, a la bonne taille et la bonne empreinte."""
    if not chemin.is_file() or chemin.stat().st_size != attendu.taille:
        return False
    return sha256_fichier(chemin) == attendu.sha256


def formater_taille(octets: float) -> str:
    for unite in ("o", "Ko", "Mo", "Go"):
        if octets < 1024:
            return f"{octets:.1f} {unite}"
        octets /= 1024
    return f"{octets:.1f} To"


def telecharger(fichier: FichierDonnees, destination: Path) -> None:
    """Télécharge un fichier dans un .part, le vérifie, puis le renomme."""
    temporaire = destination.with_suffix(destination.suffix + ".part")
    requete = urllib.request.Request(
        fichier.url, headers={"User-Agent": "python-urllib/data-downloader"}
    )

    for tentative in range(1, TENTATIVES_MAX + 1):
        try:
            with urllib.request.urlopen(requete, timeout=60) as reponse, temporaire.open("wb") as sortie:
                total = int(reponse.headers.get("Content-Length") or fichier.taille)
                recu = 0
                while bloc := reponse.read(TAILLE_BLOC):
                    sortie.write(bloc)
                    recu += len(bloc)
                    pourcentage = 100 * recu / total if total else 0
                    print(
                        f"\r    {formater_taille(recu)} / {formater_taille(total)} ({pourcentage:.0f} %)",
                        end="",
                        flush=True,
                    )
            print()

            if not fichier_valide(temporaire, fichier):
                raise ValueError("empreinte SHA-256 ou taille incorrecte")

            temporaire.replace(destination)
            return
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as erreur:
            print(f"\n    Échec de la tentative {tentative}/{TENTATIVES_MAX} : {erreur}", file=sys.stderr)
            temporaire.unlink(missing_ok=True)
            if tentative < TENTATIVES_MAX:
                time.sleep(2 * tentative)

    raise RuntimeError(f"Impossible de télécharger {fichier.nom} après {TENTATIVES_MAX} tentatives.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Télécharge les données PTB-XL / PTB-XL+ depuis PhysioNet.")
    parser.add_argument(
        "--dest",
        type=Path,
        default=DOSSIER_PAR_DEFAUT,
        help=f"dossier de destination (par défaut : {DOSSIER_PAR_DEFAUT})",
    )
    parser.add_argument("--force", action="store_true", help="retélécharger même les fichiers déjà valides")
    args = parser.parse_args()

    args.dest.mkdir(parents=True, exist_ok=True)
    print(f"Dossier de destination : {args.dest}\n")

    echecs: list[str] = []
    for fichier in FICHIERS:
        chemin = args.dest / fichier.nom
        print(f"- {fichier.nom} ({formater_taille(fichier.taille)})")

        if not args.force and fichier_valide(chemin, fichier):
            print("    Déjà présent et vérifié, ignoré.")
            continue

        try:
            telecharger(fichier, chemin)
            print("    Téléchargé et vérifié (SHA-256).")
        except RuntimeError as erreur:
            print(f"    {erreur}", file=sys.stderr)
            echecs.append(fichier.nom)

    print()
    if echecs:
        print(f"Terminé avec {len(echecs)} échec(s) : {', '.join(echecs)}", file=sys.stderr)
        return 1
    print("Toutes les données sont prêtes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
