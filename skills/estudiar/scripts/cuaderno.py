#!/usr/bin/env python3
"""Avance de un cuaderno de estudio. Solo usa la biblioteca estándar."""

import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

YOUTUBE = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
INTERVALOS = [1, 3, 7, 16, 35]
ESTADOS = {
    "sin_ayuda": "lograda",
    "con_pistas": "en_foco",
    "no": "en_foco",
    "vista": "vista",
}


class ErrorCuaderno(Exception):
    pass


def leer_json(ruta):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorCuaderno(f"No existe {ruta}") from None
    except json.JSONDecodeError as e:
        raise ErrorCuaderno(f"{ruta} no es JSON válido: {e}") from None


def errores_del_plan(plan):
    if not isinstance(plan, dict):
        return ["el plan debe ser un objeto"]
    errores = []
    for campo in ("tema", "objetivo"):
        if not plan.get(campo):
            errores.append(f"falta '{campo}'")
    secciones = plan.get("secciones")
    if not isinstance(secciones, list) or not secciones:
        return errores + ["falta 'secciones'"]

    vistos = set()

    def revisar_id(objeto, nombre):
        ident = objeto.get("id")
        if not isinstance(ident, str) or not ident:
            errores.append(f"{nombre}: 'id' debe ser un texto")
        elif ident in vistos:
            errores.append(f"id repetido: {ident}")
        else:
            vistos.add(ident)

    for n, seccion in enumerate(secciones, 1):
        nombre = f"sección {n}"
        if not isinstance(seccion, dict):
            errores.append(f"{nombre}: debe ser un objeto")
            continue
        revisar_id(seccion, nombre)
        for campo in ("titulo", "idea"):
            if not seccion.get(campo):
                errores.append(f"{nombre}: falta '{campo}'")
        metas = seccion.get("metas")
        if not isinstance(metas, list) or not metas:
            errores.append(f"{nombre}: necesita al menos una meta")
            metas = []
        propios = {seccion.get("id")}
        for k, meta in enumerate(metas, 1):
            donde = f"{nombre}, meta {k}"
            if not isinstance(meta, dict):
                errores.append(f"{donde}: debe ser un objeto")
                continue
            revisar_id(meta, donde)
            propios.add(meta.get("id"))
            for campo in ("texto", "criterio"):
                if not meta.get(campo):
                    errores.append(f"{donde}: falta '{campo}'")

        def revisar_recursos(lista, tipo, campos):
            for k, recurso in enumerate(seccion.get(lista) or [], 1):
                donde = f"{nombre}, {tipo} {k}"
                if not isinstance(recurso, dict):
                    errores.append(f"{donde}: debe ser un objeto")
                    continue
                for campo in campos:
                    if not recurso.get(campo):
                        errores.append(f"{donde}: falta '{campo}'")
                if recurso.get("para") not in propios:
                    errores.append(f"{donde}: 'para' no es una meta de la sección ni la sección")
                if recurso.get("url") and urlparse(str(recurso["url"])).hostname not in YOUTUBE:
                    errores.append(f"{donde}: 'url' no es de YouTube")

        revisar_recursos("lecturas", "lectura", ("referencia", "donde"))
        revisar_recursos(
            "videos", "vídeo", ("titulo", "profesor", "institucion", "url", "idioma", "cubre", "comprobada")
        )
    return errores


class Cuaderno:
    def __init__(self, carpeta, hoy=None):
        self.carpeta = Path(carpeta)
        self.hoy = hoy or date.today()
        self.plan = leer_json(self.carpeta / "plan.json")
        errores = errores_del_plan(self.plan)
        if errores:
            raise ErrorCuaderno("plan.json tiene errores:\n- " + "\n- ".join(errores))
        self.secciones = self.plan["secciones"]
        self.metas = {m["id"]: m for s in self.secciones for m in s["metas"]}
        self.ruta = self.carpeta / "progreso.json"
        if self.ruta.exists():
            self.progreso = leer_json(self.ruta)
        else:
            self.progreso = {
                "seccion_actual": self.secciones[0]["id"],
                "terminado": False,
                "metas": {},
                "bitacora": [],
            }

    def guardar(self):
        temporal = self.ruta.with_suffix(".tmp")
        temporal.write_text(
            json.dumps(self.progreso, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        os.replace(temporal, self.ruta)

    def anotar(self, **datos):
        self.progreso["bitacora"].append({"fecha": self.hoy.isoformat(), **datos})

    def estado_meta(self, ident):
        return self.progreso["metas"].get(ident, {}).get("estado", "sin_empezar")

    def indice_actual(self):
        for i, seccion in enumerate(self.secciones):
            if seccion["id"] == self.progreso["seccion_actual"]:
                return i
        raise ErrorCuaderno(
            f"La sección actual ({self.progreso['seccion_actual']}) ya no está en el plan"
        )

    def pendientes(self, seccion):
        return [m for m in seccion["metas"] if self.estado_meta(m["id"]) != "lograda"]

    def repasos(self):
        hoy = self.hoy.isoformat()
        return [
            self.metas[i]
            for i, p in self.progreso["metas"].items()
            if i in self.metas and p.get("repaso") and p["repaso"] <= hoy
        ]

    def registrar(self, ident, resultado, nota=None):
        if ident not in self.metas:
            raise ErrorCuaderno(f"No existe la meta {ident}")
        previa = self.progreso["metas"].get(ident, {})
        nueva = {"estado": ESTADOS[resultado], "ultima": self.hoy.isoformat()}
        if resultado == "sin_ayuda":
            repaso = previa.get("repaso")
            if repaso and self.hoy.isoformat() < repaso:
                # Acertar antes de tiempo no alarga el intervalo.
                nueva["paso"], nueva["repaso"] = previa["paso"], repaso
            else:
                paso = previa["paso"] + 1 if repaso else 0
                nueva["paso"] = min(paso, len(INTERVALOS) - 1)
                dias = INTERVALOS[nueva["paso"]]
                nueva["repaso"] = (self.hoy + timedelta(days=dias)).isoformat()
        self.progreso["metas"][ident] = nueva
        self.anotar(meta=ident, resultado=resultado, **({"nota": nota} if nota else {}))
        self.guardar()
        return nueva

    def avanzar(self, saltar=False):
        i = self.indice_actual()
        faltan = [m["id"] for m in self.pendientes(self.secciones[i])]
        if faltan and not saltar:
            raise ErrorCuaderno(
                f"Faltan metas: {', '.join(faltan)}. Usa --saltar si quien aprende prefiere pasar."
            )
        ultima = i + 1 == len(self.secciones)
        if ultima:
            self.progreso["terminado"] = True
        else:
            self.progreso["seccion_actual"] = self.secciones[i + 1]["id"]
        self.anotar(seccion=self.secciones[i]["id"], resultado="saltada" if faltan else "superada")
        self.guardar()
        return None if ultima else self.secciones[i + 1]

    def resumen(self):
        i = self.indice_actual()
        logradas = sum(self.estado_meta(m) == "lograda" for m in self.metas)
        lineas = [f"{self.plan['tema']}: {logradas} de {len(self.metas)} metas logradas"]
        if self.progreso["terminado"]:
            lineas.append("Plan recorrido hasta el final")
        for k, seccion in enumerate(self.secciones):
            total = len(seccion["metas"])
            hechas = total - len(self.pendientes(seccion))
            marca = ">" if k == i and not self.progreso["terminado"] else " "
            lineas.append(f"{marca} {seccion['id']}. {seccion['titulo']} ({hechas}/{total})")
            if k <= i or hechas:
                for meta in seccion["metas"]:
                    lineas.append(f"    {meta['id']} [{self.estado_meta(meta['id'])}] {meta['texto']}")
        repasos = self.repasos()
        if repasos:
            lineas.append("Repasos para hoy: " + ", ".join(m["id"] for m in repasos))
        return "\n".join(lineas)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    ordenes = parser.add_subparsers(dest="orden", required=True)
    for nombre in ("validar", "estado", "registrar", "avanzar", "repasos"):
        orden = ordenes.add_parser(nombre)
        orden.add_argument("carpeta")
        if nombre == "registrar":
            orden.add_argument("meta")
            orden.add_argument("resultado", choices=sorted(ESTADOS))
            orden.add_argument("--nota")
        if nombre == "avanzar":
            orden.add_argument("--saltar", action="store_true")
    args = parser.parse_args(argv)

    try:
        cuaderno = Cuaderno(args.carpeta)
        if args.orden == "validar":
            print(f"Plan válido: {len(cuaderno.secciones)} secciones, {len(cuaderno.metas)} metas")
        elif args.orden == "estado":
            print(cuaderno.resumen())
        elif args.orden == "registrar":
            meta = cuaderno.registrar(args.meta, args.resultado, args.nota)
            cola = f", repaso el {meta['repaso']}" if meta.get("repaso") else ""
            print(f"{args.meta}: {meta['estado']}{cola}")
        elif args.orden == "avanzar":
            siguiente = cuaderno.avanzar(args.saltar)
            if siguiente:
                print(f"Ahora: {siguiente['id']}. {siguiente['titulo']}")
            else:
                print("Era la última sección")
        else:
            metas = cuaderno.repasos()
            print("\n".join(f"{m['id']} {m['texto']}" for m in metas) or "Nada que repasar hoy")
    except ErrorCuaderno as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
