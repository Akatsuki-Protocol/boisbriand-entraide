import os
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from scripts.deploiement.demarrage import main as demarrer
from scripts.deploiement.integrite import construire, verifier, empreinte
from scripts.deploiement.manifestes import (
    enregistrer, verifier_version_persistante
)
from scripts.deploiement.runtime import main as runtime

ROUTES = (
    "manifest.webmanifest", "icon.svg", "favicon.ico",
    "robots.txt", "sitemap.xml"
)


class CacheRoutesTests(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / "entraide-livraisons"
        self.sha = "a" * 40
        self.version = self.root / "releases" / self.sha
        for dossier in (
            ".next/static", "node_modules/@prisma/engines",
            "prisma/migrations"
        ):
            (self.version / dossier).mkdir(parents=True)
        for nom, contenu in {
            ".revision": self.sha,
            ".next/BUILD_ID": "build",
            ".next/static/app.js": "code",
            "package.json": "{}",
            "package-lock.json": "{}",
            "prisma/schema.prisma": "schema",
            "prisma/migrations/init.sql": "sql",
            "node_modules/@prisma/engines/schema-engine": "moteur",
        }.items():
            (self.version / nom).write_text(contenu)
        (self.root / "active").symlink_to(self.version)
        self.manifeste = construire(self.version, self.sha)
        self.manifeste_path = enregistrer(
            self.root, self.version, self.manifeste
        )
        self.cache = self.version / ".next/server/route-cache/APP_ROUTE"

    def creer(self, nom="robots.txt.body", dossier="b" * 64):
        p = self.cache / dossier / "$" / nom
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("cache généré")
        return p

    def valide(self):
        return verifier(
            self.version, self.manifeste, self.sha,
            cache_routes_execution=True
        )

    def test_reproduction_incident_dix_fichiers(self):
        avant = self.manifeste_path.read_bytes()
        for i, route in enumerate(ROUTES):
            for extension in ("body", "meta"):
                self.creer(f"{route}.{extension}", str(i) * 64)
        self.assertFalse(verifier(
            self.version, self.manifeste, self.sha
        ))
        self.assertTrue(self.valide())
        self.assertTrue(verifier_version_persistante(
            self.root, self.version, cache_routes_execution=True
        ))
        self.assertFalse(verifier_version_persistante(
            self.root, self.version
        ))
        self.assertEqual(self.manifeste_path.read_bytes(), avant)

    def test_enregistrement_reste_strict(self):
        self.creer()
        with self.assertRaises(ValueError):
            enregistrer(self.root, self.version, self.manifeste)

    def test_fichier_reference_modifie(self):
        self.creer()
        (self.version / ".next/static/app.js").write_text("altéré")
        self.assertFalse(self.valide())

    def test_fichier_reference_supprime(self):
        self.creer()
        (self.version / ".next/static/app.js").unlink()
        self.assertFalse(self.valide())

    def test_moteur_modifie(self):
        self.creer()
        (self.version / "node_modules/@prisma/engines/schema-engine"
         ).write_text("altéré")
        self.assertFalse(self.valide())

    def test_ajout_non_autorise(self):
        self.creer()
        (self.version / ".next/static/autre.js").write_text("code")
        self.assertFalse(self.valide())

    def test_cache_nom_non_autorise(self):
        self.creer("route.js.body")
        self.assertFalse(self.valide())

    def test_cache_extension_non_autorisee(self):
        self.creer("robots.txt.js")
        self.assertFalse(self.valide())

    def test_cache_hash_non_autorise(self):
        self.creer(dossier="invalide")
        self.assertFalse(self.valide())

    def test_cache_sous_repertoire_non_autorise(self):
        p = self.creer()
        p.unlink()
        p.mkdir()
        (p / "autre.js").write_text("code")
        self.assertFalse(self.valide())

    def test_cache_lien_symbolique(self):
        p = self.creer()
        p.unlink()
        p.symlink_to(self.version / "package.json")
        self.assertFalse(self.valide())

    def test_cache_dossier_symbolique(self):
        cible = self.home / "ailleurs"
        cible.mkdir()
        p = self.cache / ("b" * 64)
        p.parent.mkdir(parents=True)
        p.symlink_to(cible, target_is_directory=True)
        self.assertFalse(self.valide())

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO non disponible")
    def test_cache_fichier_special(self):
        p = self.creer()
        p.unlink()
        os.mkfifo(p)
        self.assertFalse(self.valide())

    def test_cache_preexistant_reference_modifie(self):
        p = self.creer()
        self.manifeste = construire(self.version, self.sha)
        self.assertTrue(self.valide())
        p.write_text("altéré")
        self.assertFalse(self.valide())

    def test_cache_preexistant_reference_supprime(self):
        p = self.creer()
        self.manifeste = construire(self.version, self.sha)
        p.unlink()
        self.assertFalse(self.valide())

    def test_ancien_format(self):
        self.manifeste = construire(self.version, self.sha, 1)
        self.creer()
        self.assertTrue(self.valide())

    def test_cache_disparu_pendant_inventaire(self):
        p = self.creer()
        vrai_lstat = Path.lstat

        def lstat(chemin, *args, **kwargs):
            if chemin == p:
                raise FileNotFoundError(str(chemin))
            return vrai_lstat(chemin, *args, **kwargs)

        with patch.object(Path, "lstat", lstat):
            self.assertTrue(self.valide())

    def test_cache_non_hache_en_exploitation(self):
        p = self.creer()

        def hacher(chemin):
            self.assertNotEqual(chemin, p)
            return empreinte(chemin)

        with patch(
            "scripts.deploiement.integrite.empreinte",
            side_effect=hacher
        ):
            self.assertTrue(self.valide())

    def test_manifeste_invalide(self):
        self.creer()
        self.manifeste["fichiers"] = []
        self.assertFalse(self.valide())

    def test_demarrage_cache_regenere(self):
        self.creer()
        with patch.object(Path, "home", return_value=self.home):
            self.assertEqual(demarrer(), 0)
            self.assertEqual(demarrer(), 0)

    def test_demarrage_refuse_alteration(self):
        self.creer()
        (self.version / ".next/BUILD_ID").write_text("altéré")
        with patch.object(Path, "home", return_value=self.home):
            with self.assertRaisesRegex(ValueError, "Reference de demarrage"):
                demarrer()

    def verifier_runtime(self, attendu):
        (self.root / "activation.json").write_text('{"autorise":true}')

        def executer(racine, preparation, backup, restart, health, autoriser):
            self.assertEqual(health(), attendu)
            return "DEJA_DEPLOYE" if attendu else "REFUS_SANTE_ACTIVE"

        with patch("sys.argv", ["runtime", "--executer"]), patch.object(
            Path, "home", return_value=self.home
        ), patch("scripts.deploiement.runtime.executer", side_effect=executer) as agent, patch(
            "scripts.deploiement.runtime.attendre_sante", return_value=True
        ) as sonde:
            self.assertEqual(runtime(), 0)
            agent.assert_called_once()
            self.assertEqual(sonde.call_count, int(attendu))

    def test_runtime_cache_regenere(self):
        self.creer()
        self.verifier_runtime(True)

    def test_runtime_refuse_alteration(self):
        self.creer()
        (self.version / ".next/BUILD_ID").write_text("altéré")
        self.verifier_runtime(False)
