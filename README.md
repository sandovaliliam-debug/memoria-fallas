# Memoria de fallas

Prototipo que convierte los relatos de técnicos de mantenimiento en una memoria consultable: un grafo **síntoma → diagnóstico → pasos → resultado**. Ante una falla nueva, sugiere lo que funcionó antes en fallas parecidas, ordenado por cuántas veces resolvió el problema, y cita los casos reales de donde sale.

Lo construí como demo para mi postulación al Quest 1 de UTEC Ventures V1 ("Memoria procedural para operaciones industriales").

## El problema

En una mina o planta, saber resolver una falla vive en la cabeza de pocos técnicos senior. Los manuales dicen qué debería pasar, no cómo se resolvió la falla la última vez. Cuando el que sabe no está, el diagnóstico empieza casi desde cero.

## Cómo funciona

1. **Relato.** El técnico cuenta cómo resolvió la falla, como lo diría en una nota de voz. En esta demo los relatos ya están transcritos a texto (`data/relatos.txt`).
2. **Extracción con IA** (`memoria/extraer.py`). Claude convierte el relato desordenado en un registro estructurado (`memoria/modelo.py`): equipo, síntoma, diagnóstico, pasos, repuestos, resultado y tiempo. Si falta un dato clave, lo marca para hacerle al técnico una sola pregunta corta.
3. **Grafo** (`memoria/grafo.py`). Cada registro se guarda como nodos y aristas. Reglas fijas normalizan el texto, unifican sinónimos ("vibra", "vibración") y descartan relatos duplicados.
4. **Consulta.** Para un síntoma nuevo, busca síntomas parecidos y ordena los diagnósticos por parecido y tasa de éxito.

La IA solo se usa donde hace falta (entender lenguaje desordenado). Lo demás son reglas deterministas, más fáciles de auditar.

## Cómo correrlo

```bash
pip install -r requirements.txt

# Con registros ya extraídos (no necesita credenciales)
python demo.py "la bomba vibra fuerte en el motor" --tipo "bomba centrífuga"

# Extrayendo los relatos con Claude
ant auth login   # o define ANTHROPIC_API_KEY
python demo.py --con-ia "la bomba vibra fuerte en el motor"
python demo.py --registrar "el compresor C-2 se apagaba, era el contactor quemado, lo cambié"

# Pruebas
python -m pytest -q
```

Ejemplo de salida:

```
Síntoma: la bomba vibra fuerte en el motor

1. rodamiento del lado acople sin grasa y con juego  (funcionó 2 de 2 veces, puntaje 0.675)
     - Cambiar rodamiento 6308 del lado acople
     - Verificar vibración
     Casos: bomba centrífuga B-2 (Técnico A, resuelto), bomba centrífuga B-7 (Técnico D, resuelto)

2. desalineamiento entre motor y bomba  (funcionó 1 de 1 veces, puntaje 0.367)
     ...
```

## Limitaciones y próximos pasos

- Los relatos son **inventados** para la demo; no vienen de una planta real.
- Falta el paso de voz a texto (por ejemplo, notas de voz de WhatsApp transcritas automáticamente).
- La búsqueda de síntomas parecidos usa palabras clave y sinónimos; el siguiente paso es búsqueda semántica.
- El grafo vive en memoria y se exporta a `data/grafo.json`; en producción iría en una base de grafos.
- Falta un set de evaluación con fallas reales para medir si el diagnóstico correcto aparece entre las 3 primeras sugerencias.
