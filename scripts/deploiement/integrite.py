import hashlib
import json
import re
import stat

from pathlib import Path

from scripts.deploiement.livraison import verifier_version

SHA = re.compile(r"[0-9a-f]{40}")

# Seules les entrées de cache des routes publiques constatées en
# exploitation peuvent être omises, et uniquement si elles sont absentes
# du manifeste original. Aucun répertoire complet n'est exempté.
CACHE_ROUTES = re.compile(
    r"\.next/server/route-cache/APP_ROUTE/[0-9a-f]{64}/\$"
    r"/(?:manifest\.webmanifest|icon\.svg|favicon\.ico|"
    r"robots\.txt|sitemap\.xml)\.(?:body|meta)"
)

def empreinte(fichier):
    h = hashlib.sha256()

    with Path(fichier).open("rb") as f:
        for bloc in iter(lambda: f.read(1048576), b""):
            h.update(bloc)

    return h.hexdigest()

def inventaire(version, *, fichiers_attendus=None):
    version = Path(version).resolve(strict=True)
    verifier_version(version)

    resultat = {}

    for nom in (
        "package.json",
        "package-lock.json",
        "prisma/schema.prisma",
        ".revision"
    ):
        p = version / nom

        if not p.is_file() or p.is_symlink():
            raise ValueError("Fichier invalide: " + nom)

        resultat[nom] = empreinte(p)

    for dossier in ("prisma/migrations", ".next"):
        racine = version / dossier

        if not racine.is_dir() or racine.is_symlink():
            raise ValueError("Dossier invalide")

        for p in sorted(racine.rglob("*")):
            relatif = p.relative_to(version)

            if dossier == ".next" and (
                "cache" in relatif.parts[1:2]
            ):
                continue

            nom = str(relatif)
            cache_variable = (
                fichiers_attendus is not None
                and nom not in fichiers_attendus
                and CACHE_ROUTES.fullmatch(relatif.as_posix()) is not None
            )
            try:
                mode = p.lstat().st_mode
            except FileNotFoundError:
                # Une entrée de cache non référencée peut disparaître
                # pendant la vérification de santé en exploitation.
                if cache_variable:
                    continue
                raise

            if stat.S_ISLNK(mode):
                raise ValueError("Lien inattendu")

            if stat.S_ISREG(mode):
                if not cache_variable:
                    resultat[nom] = empreinte(p)
            elif not stat.S_ISDIR(mode):
                raise ValueError("Entree non reguliere: " + nom)

    return resultat


def inventaire_moteurs(version):
    version = Path(version)
    resultat = {}

    for relatif in (
        "node_modules/@prisma/engines",
        "node_modules/.prisma/client"
    ):
        dossier = version / relatif

        courant = version

        for composant in Path(relatif).parts:
            courant = courant / composant

            if courant.is_symlink():
                raise ValueError("Lien dossier moteur interdit")

        if not dossier.is_dir():
            continue

        for fichier in sorted(dossier.rglob("*")):
            if fichier.is_symlink():
                raise ValueError("Lien moteur interdit")

            if not (
                "query_engine" in fichier.name
                or "schema-engine" in fichier.name
            ):
                continue

            if fichier.is_symlink():
                raise ValueError("Lien moteur interdit")

            if fichier.is_file():
                resultat[
                    fichier.relative_to(version).as_posix()
                ] = empreinte(fichier)

    return resultat


def construire(
    version, revision, format_manifeste=2, *, fichiers_attendus=None
):
    version = Path(version)

    if not SHA.fullmatch(revision):
        raise ValueError("Revision invalide")

    if (version / ".revision").read_text().strip() != revision:
        raise ValueError("Revision incoherente")

    if type(format_manifeste) is not int:
        raise ValueError("Format invalide")

    if format_manifeste not in (1, 2):
        raise ValueError("Format inconnu")

    fichiers = dict(inventaire(
        version, fichiers_attendus=fichiers_attendus
    ))

    if format_manifeste == 2:
        fichiers.update(inventaire_moteurs(version))

    return {
        "format": format_manifeste,
        "revision": revision,
        "fichiers": fichiers,
    }


def verifier(version, manifeste, revision, *, cache_routes_execution=False):
    if not isinstance(manifeste, dict):
        return False

    try:
        attendus = manifeste.get("fichiers")
        if not isinstance(attendus, dict):
            return False

        return construire(
            version,
            revision,
            manifeste.get("format"),
            fichiers_attendus=attendus if cache_routes_execution else None
        ) == manifeste
    except (OSError, ValueError, TypeError):
        return False


def charger(chemin):
    return json.loads(Path(chemin).read_text())
