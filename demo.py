"""Demo de memoria de fallas.

Uso:
    python demo.py "la bomba vibra fuerte"            # consulta con registros ya extraídos
    python demo.py "la bomba vibra fuerte" --tipo "bomba centrífuga"
    python demo.py --con-ia "la bomba vibra fuerte"   # extrae los relatos con Claude (necesita credenciales)
    python demo.py --registrar "relato del técnico"  # muestra cómo un relato se vuelve registro (con Claude)
"""

import argparse
import re
from pathlib import Path

from memoria.extraer import cargar_extraidos, extraer_con_ia
from memoria.grafo import GrafoFallas

DATA = Path(__file__).parent / "data"


def leer_relatos(ruta: Path) -> list[str]:
    texto = ruta.read_text(encoding="utf-8")
    bloques = re.split(r"^## R\d+\s*$", texto, flags=re.MULTILINE)[1:]
    return [b.strip() for b in bloques if b.strip()]


def construir_grafo(con_ia: bool) -> GrafoFallas:
    if con_ia:
        registros = [extraer_con_ia(r) for r in leer_relatos(DATA / "relatos.txt")]
    else:
        registros = cargar_extraidos(DATA / "extraidos.json")
    grafo = GrafoFallas()
    for r in registros:
        grafo.agregar(r)
    print(f"Grafo cargado: {len(registros)} relatos, {grafo.duplicados} duplicado(s) descartado(s).")
    grafo.guardar(DATA / "grafo.json")
    return grafo


def main() -> None:
    p = argparse.ArgumentParser(description="Consulta qué resolvió antes una falla parecida.")
    p.add_argument("sintoma", nargs="?", help="Síntoma de la falla nueva")
    p.add_argument("--tipo", help="Filtrar por tipo de equipo, p. ej. 'bomba centrífuga'")
    p.add_argument("--con-ia", action="store_true", help="Extraer los relatos con Claude en vez de usar los ya extraídos")
    p.add_argument("--registrar", metavar="RELATO", help="Convertir un relato en registro con Claude y mostrarlo")
    args = p.parse_args()

    if args.registrar:
        registro = extraer_con_ia(args.registrar)
        print(registro.model_dump_json(indent=2))
        if registro.falta:
            print("\nPregunta corta al técnico: ¿Puedes indicar " + " y ".join(registro.falta) + "?")
        return

    if not args.sintoma:
        p.error("Escribe un síntoma, por ejemplo: python demo.py \"la bomba vibra fuerte\"")

    grafo = construir_grafo(args.con_ia)
    sugerencias = grafo.consultar(args.sintoma, args.tipo)
    print(f"\nSíntoma: {args.sintoma}\n")
    if not sugerencias:
        print("No hay fallas parecidas registradas todavía.")
        return
    for i, s in enumerate(sugerencias, 1):
        print(f"{i}. {s.diagnostico}  (funcionó {s.resueltos} de {s.intentos} veces, puntaje {s.puntaje})")
        for paso in s.pasos:
            print(f"     - {paso}")
        casos = ", ".join(f"{c['equipo']} ({c['tecnico']}, {c['resultado']})" for c in s.casos)
        print(f"     Casos: {casos}\n")


if __name__ == "__main__":
    main()
