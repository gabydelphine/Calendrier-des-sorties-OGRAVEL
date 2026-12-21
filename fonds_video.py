"""Prépare des vidéos de fond pour l'appli à partir de l'album Google Photos.

Lit fonds-a-faire.json, télécharge chaque vidéo (adresse de l'album + « =dv »),
la recadre au format téléphone (360x640, 24 images/s, sans son), garde 18 s à
partir du début indiqué, et crée l'image d'attente (.jpg) dans app/fonds.
Le fichier config.json n'est pas modifié : on ajoute les fonds à la liste
« fonds » une fois l'aperçu validé.
"""
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
DOSSIER = BASE / "app" / "fonds"
DUREE = 18


def telecharger(url, chemin):
    req = urllib.request.Request(url + "=dv", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(chemin, "wb") as f:
        while True:
            bloc = r.read(1 << 20)
            if not bloc:
                break
            f.write(bloc)


def main():
    liste = json.loads((BASE / "fonds-a-faire.json").read_text(encoding="utf-8"))["videos"]
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for v in liste:
        with tempfile.TemporaryDirectory() as tmp:
            brut = Path(tmp) / "brut.mp4"
            telecharger(v["url"], brut)
            print(f"{v['nom']} : {brut.stat().st_size // 1024} Ko téléchargés ({v.get('source', '')})")
            sortie = DOSSIER / (v["nom"] + ".mp4")
            filtre = "scale=360:640:force_original_aspect_ratio=increase,crop=360:640,fps=24,format=yuv420p"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(v.get("debut", 0)), "-i", str(brut),
                            "-t", str(v.get("duree", DUREE)), "-an", "-vf", filtre, "-c:v", "libx264", "-preset", "slow",
                            "-crf", "28", "-movflags", "+faststart", str(sortie)], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(sortie), "-frames:v", "1",
                            "-q:v", "5", str(DOSSIER / (v["nom"] + ".jpg"))], check=True)
            print(f"  -> {sortie.name} : {sortie.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
