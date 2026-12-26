import copy
import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "skills/estudiar/scripts"))
from cuaderno import Cuaderno, ErrorCuaderno, errores_del_plan  # noqa: E402

PLAN = {
    "tema": "T",
    "objetivo": "O",
    "secciones": [
        {
            "id": "1", "titulo": "A", "idea": "i",
            "metas": [
                {"id": "1.1", "texto": "t", "criterio": "c"},
                {"id": "1.2", "texto": "t", "criterio": "c"},
            ],
            "lecturas": [{"referencia": "r", "donde": "d", "para": "1.1"}],
        },
        {"id": "2", "titulo": "B", "idea": "i",
         "metas": [{"id": "2.1", "texto": "t", "criterio": "c"}]},
    ],
}
HOY = date(2026, 1, 1)


class Pruebas(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "plan.json").write_text(json.dumps(PLAN))

    def abrir(self, dias=0):
        return Cuaderno(self.dir, HOY + timedelta(days=dias))

    def test_no_avanza_si_faltan_metas(self):
        self.abrir().registrar("1.1", "sin_ayuda")
        with self.assertRaisesRegex(ErrorCuaderno, "1.2"):
            self.abrir().avanzar()
        self.assertEqual(self.abrir().progreso["seccion_actual"], "1")

    def test_saltar_deja_las_metas_pendientes(self):
        self.abrir().avanzar(saltar=True)
        c = self.abrir()
        self.assertEqual(c.progreso["seccion_actual"], "2")
        self.assertEqual(c.progreso["bitacora"][-1]["resultado"], "saltada")
        self.assertIn("1.1 [sin_empezar]", c.resumen())

    def test_avanza_con_todo_logrado_y_termina(self):
        for m in ("1.1", "1.2"):
            self.abrir().registrar(m, "sin_ayuda")
        self.assertEqual(self.abrir().avanzar()["id"], "2")
        self.abrir().registrar("2.1", "sin_ayuda")
        self.assertIsNone(self.abrir().avanzar())
        self.assertTrue(self.abrir().progreso["terminado"])

    def test_solo_sin_ayuda_logra_la_meta(self):
        for resultado in ("con_pistas", "no", "vista"):
            self.abrir().registrar("1.1", resultado)
            self.assertNotEqual(self.abrir().estado_meta("1.1"), "lograda")

    def test_repasos_se_espacian(self):
        dia = 0
        for intervalo in (1, 3, 7, 16, 35, 35):
            self.abrir(dia).registrar("1.1", "sin_ayuda")
            self.assertEqual(self.abrir(dia + intervalo - 1).repasos(), [])
            dia += intervalo
            self.assertEqual([m["id"] for m in self.abrir(dia).repasos()], ["1.1"])

    def test_acertar_antes_no_alarga_el_repaso(self):
        self.abrir().registrar("1.1", "sin_ayuda")
        antes = self.abrir().progreso["metas"]["1.1"]["repaso"]
        self.abrir().registrar("1.1", "sin_ayuda")
        self.assertEqual(self.abrir().progreso["metas"]["1.1"]["repaso"], antes)

    def test_fallar_un_repaso_reinicia(self):
        self.abrir().registrar("1.1", "sin_ayuda")
        self.abrir(1).registrar("1.1", "no")
        self.assertEqual(self.abrir(9).repasos(), [])
        self.assertEqual(self.abrir(9).registrar("1.1", "sin_ayuda")["paso"], 0)

    def test_meta_inexistente(self):
        with self.assertRaises(ErrorCuaderno):
            self.abrir().registrar("9.9", "no")

    def test_validacion(self):
        self.assertEqual(errores_del_plan(PLAN), [])
        malo = copy.deepcopy(PLAN)
        malo["secciones"][1]["metas"][0]["id"] = "1.1"
        del malo["secciones"][0]["metas"][0]["criterio"]
        malo["secciones"][0]["lecturas"][0]["para"] = "2.1"
        self.assertEqual(len(errores_del_plan(malo)), 3)

    def test_videos(self):
        video = {
            "titulo": "t", "profesor": "p", "institucion": "u", "idioma": "inglés",
            "url": "https://www.youtube.com/watch?v=x", "cubre": "c", "para": "1.1",
            "comprobada": "https://ocw.mit.edu/x",
        }
        plan = copy.deepcopy(PLAN)
        plan["secciones"][0]["videos"] = [video]
        self.assertEqual(errores_del_plan(plan), [])
        for cambio in ({"institucion": ""}, {"comprobada": ""},
                       {"url": "https://youtube.com.example.org/x"}, {"para": "2.1"}):
            plan["secciones"][0]["videos"] = [{**video, **cambio}]
            self.assertEqual(len(errores_del_plan(plan)), 1, cambio)

    def test_ejemplos_validos(self):
        planes = list((RAIZ / "ejemplos").glob("*/plan.json"))
        self.assertTrue(planes)
        for ruta in planes:
            self.assertEqual(errores_del_plan(json.loads(ruta.read_text(encoding="utf-8"))), [])


if __name__ == "__main__":
    unittest.main()
