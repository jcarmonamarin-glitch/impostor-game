import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_build():
    spec = importlib.util.spec_from_file_location("impostor_build", ROOT / "src" / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build = load_build()


class WordsValidationTests(unittest.TestCase):
    def test_real_word_bank_is_valid(self):
        words = build.load_words()
        self.assertEqual(len(words), 17)
        self.assertEqual(sum(len(pairs) for pairs in words.values()), 2550)
        self.assertEqual(len(words["Navidad"]), 150)
        self.assertEqual(len(words["Marvel"]), 150)
        self.assertEqual(len(words["Años 80"]), 150)
        self.assertEqual(len(words["Años 90"]), 150)
        self.assertEqual(len(words["Años 2000"]), 150)
        self.assertEqual(len(words["Años 2010"]), 150)
        self.assertEqual(len(words["Disney"]), 150)

    def test_same_word_allowed_in_different_categories(self):
        words = {
            "Animales": [["Tiburón", "Música"]],
            "Cine y series": [["Tiburón", "Bañistas"]],
        }
        self.assertIs(build.validate_words(words), words)

    def test_duplicate_inside_category_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "repetida"):
            build.validate_words({"Animales": [["Gato", "Siesta"], ["gato", "Noche"]]})

    def test_empty_texts_are_rejected(self):
        for words in (
            {"": [["Gato", "Siesta"]]},
            {"Animales": []},
            {"Animales": [["", "Siesta"]]},
            {"Animales": [["Gato", "  "]]},
        ):
            with self.subTest(words=words):
                with self.assertRaises(ValueError):
                    build.validate_words(words)

    def test_hint_equal_to_word_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "pista"):
            build.validate_words({"Animales": [["Gato", "gato"]]})

    def test_malformed_pair_is_rejected(self):
        for pair in (["Gato"], ["Gato", "Siesta", "extra"], "Gato"):
            with self.subTest(pair=pair):
                with self.assertRaises(ValueError):
                    build.validate_words({"Animales": [pair]})


class GeneratedHtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = build.build_html()
        cls.source = (ROOT / "src" / "src.html").read_text(encoding="utf-8")

    def test_placeholders_are_replaced(self):
        self.assertNotIn("/*FONTS*/", self.html)
        self.assertNotIn("/*WORDS*/", self.html)
        self.assertIn('"Tiburón"', self.html)

    def test_committed_index_matches_regeneration(self):
        committed = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertEqual(committed, self.html)

    def test_public_metadata_and_mobile_polish(self):
        for expected in (
            "viewport-fit=cover",
            "env(safe-area-inset-bottom)",
            'name="description"',
            'property="og:title"',
            'name="twitter:card"',
            'rel="icon"',
            'rel="manifest"',
        ):
            self.assertIn(expected, self.html)
        self.assertNotIn("<claude-share>", self.html)
        self.assertNotIn("claude:search", self.html)
        self.assertNotIn("menos uno", self.html)

    def test_gameplay_features_are_present(self):
        for expected in (
            "resetScoreYes",
            "moveP",
            "duplicateNames",
            "recommendedImp",
            "Modo caótico",
            "recheckPick",
            "voteCounts",
            "tieSecret",
            "tieOpen",
            "usedKey",
            "vibrate",
            "fullscreen",
            "requestFullscreen",
            "exitFullscreen",
            "fullscreenchange",
            "Pantalla completa",
            "Salir de pantalla completa",
        ):
            self.assertIn(expected, self.source)

    def test_impostor_without_hint_does_not_see_category(self):
        # Con la pista desactivada, la carta del impostor no muestra ni la
        # pista ni la categoría; la categoría solo es el sustituto cuando la
        # pista está activada pero la palabra no trae una.
        self.assertIn("S.cfg.hint?(g.hint?", self.source)
        self.assertNotIn("g.hint&&S.cfg.hint?", self.source)

    def test_remote_word_bank_update(self):
        # Al arrancar se intenta descargar src/words.json del repositorio
        # (relativo en la web, absoluto en la APK embebida), se valida antes
        # de sustituir el banco y se cachea en localStorage; sin conexión
        # se juega con la caché o con las palabras embebidas.
        for expected in (
            "https://jcarmonamarin-glitch.github.io/impostor-game/src/words.json",
            "'src/words.json'",
            "validWords",
            "applyWords",
            "fetchWords();",
            "impostor-words-v1",
            "AbortController",
            "cache:'no-cache'",
        ):
            self.assertIn(expected, self.source)

    def test_card_screen_next_button_always_enabled(self):
        # En el reparto solo hay dos acciones: mantener pulsado el telón
        # para ver la carta y «Siguiente» abajo, siempre visible y activo
        # (también para la última persona), sin «Lo tengo».
        self.assertIn(
            '<button class="btn" data-a="seen">'
            "${g.recheck?'Ya la recuerdo':'Siguiente'}</button>",
            self.source,
        )
        self.assertNotIn("Listo, ya estamos todos", self.source)
        self.assertNotIn("Lo tengo", self.source)

    def test_remember_word_button_always_available_in_game(self):
        # El botón «Recordar mi palabra» está en debate, votación y
        # recuento, y la consulta privada vuelve a la pantalla de origen
        # sin perder el estado de la votación ni el temporizador.
        self.assertGreaterEqual(self.source.count("Recordar mi palabra"), 3)
        for expected in (
            "recheckReturn",
            "['debate','vote','tally'].includes(S.scr)",
            "const back=g.recheckReturn||'debate'",
            "recheckWasRunning",
        ):
            self.assertIn(expected, self.source)

    def test_game_menu_restart_and_new_round(self):
        # Menú siempre visible en la barra durante la partida: ronda nueva
        # con los mismos jugadores o empezar de nuevo en la configuración,
        # ambos con confirmación y conservando el marcador.
        for expected in (
            "gameMenu",
            "newRoundAsk",
            "newRoundYes",
            "restartGameAsk",
            "restartGameYes",
            "Ronda nueva o empezar de nuevo",
            "inGame()",
        ):
            self.assertIn(expected, self.source)

    def test_no_intermediate_pass_screen(self):
        # Sin pantalla intermedia de paso: los telones de carta salen uno
        # tras otro, con el nombre en grande arriba y «Siguiente» abajo.
        # Igual en la votación secreta y en la reconsulta de palabra.
        for forbidden in (
            "'pass'",
            "Le toca a",
            "Le toca votar a",
            "Que no mire nadie más",
            "toCard",
            "toVote",
        ):
            self.assertNotIn(forbidden, self.source)
        for expected in (
            "if(++g.i<g.alive.length)go('card');else{g.phase='talk';g.i=0;go('debate')}",
            "recheckGo(){S.g.recheck=chosen();save();go('card')}",
            "if(++g.i<g.alive.length)return go('vote');",
            '<h2 class="big" tabindex="-1">${esc(nm(p))}</h2>',
        ):
            self.assertIn(expected, self.source)

    def test_debate_has_no_turn_guide_but_keeps_random_starter(self):
        # Sin guía de turnos en el debate: ni botón «Siguiente turno» ni
        # indicador de a quién le toca hablar. Se conserva la animación
        # aleatoria de quién empieza y el debate queda libre, con
        # temporizador, «Ir a votar» y «Recordar mi palabra». Los estados
        # guardados antiguos con turnStep se ignoran al cargar.
        for forbidden in (
            "Siguiente turno",
            "nextTurn",
            "updateTurn",
            "turnStep",
            "turnBox",
            "Turno de",
            "por turnos",
        ):
            self.assertNotIn(forbidden, self.source)
        for expected in (
            "¿Quién empieza?",
            "ring.classList.add('spin')",
            "g.starter=+f[w].dataset.id",
            "'Empieza '+nm(p)",
            "b.textContent='Ir a votar'",
            "Recordar mi palabra",
            "starter:alive.includes(+d.g.starter)?+d.g.starter:null",
        ):
            self.assertIn(expected, self.source)

    def test_resume_returns_to_card_or_vote_screen(self):
        # Al continuar, la carta y el voto secreto se reanudan en su
        # propia pantalla (nombre en grande, secreto tras el telón).
        self.assertIn(
            "go(['card','debate','vote','tally','reveal','recheckPick']"
            ".includes(at)?at:'card')",
            self.source,
        )


class PwaTests(unittest.TestCase):
    def test_manifest_and_icons(self):
        manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "./index.html")
        self.assertEqual(
            manifest["icons"],
            [{
                "purpose": "any maskable",
                "sizes": "any",
                "src": "icons/icon.svg",
                "type": "image/svg+xml",
            }],
        )
        icon = (ROOT / "icons" / "icon.svg").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 512 512"', icon)

    def test_service_worker_strategy(self):
        sw = (ROOT / "sw.js").read_text(encoding="utf-8")
        self.assertIn("request.mode === 'navigate'", sw)
        self.assertIn("fetch(request)", sw)
        self.assertIn("caches.match('./index.html'", sw)

    def test_service_worker_registration_is_guarded(self):
        source = (ROOT / "src" / "src.html").read_text(encoding="utf-8")
        self.assertIn("/^https?:$/.test(location.protocol)", source)
        self.assertIn("navigator.serviceWorker.register('sw.js')", source)


if __name__ == "__main__":
    unittest.main()
