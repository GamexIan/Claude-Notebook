# Claude Notebook

Plugin de Claude Code (`cuaderno-socratico`) para aprender cualquier tema a base de preguntas, inspirado en Gemini Notebook (antes NotebookLM) y su Learning Guide. No te da la respuesta: te pregunta, te da pistas y comprueba que lo entiendes antes de proponerte la siguiente sección.

## Instalar

En Claude Code:

```text
/plugin marketplace add GamexIan/Claude-Notebook
/plugin install cuaderno-socratico@cuaderno-socratico
```

Necesita Python 3 y, mientras el repositorio sea privado, que tu git tenga acceso a él.

## Usar

```text
/cuaderno-socratico:estudiar teorema de Noether
/cuaderno-socratico:estudiar continuar
/cuaderno-socratico:estudiar repasar
/cuaderno-socratico:estudiar avance
```

Puedes dar tus PDF y apuntes al empezar. El avance se guarda en `cuadernos/<tema>/`, en la carpeta donde abras Claude Code.

Sirve para cualquier tema. Hay dos planes de ejemplo, uno de física (`ejemplos/qft-noether`) y otro de historia (`ejemplos/revolucion-francesa`). Para probarlos, copia la carpeta dentro de `cuadernos/` y usa `continuar`. Cada persona tiene sus cuadernos en su propio equipo.

## Cómo se avanza

Cada sección tiene una idea central, metas del tipo "deberías poder hacer esto sin mirar", lecturas con el lugar exacto y clases universitarias de YouTube. Al cerrarla respondes una pregunta nueva por meta, sin pistas. Si las cumples, pasas. Si no, te dice qué falta y qué releer, pero **puedes pasar igualmente**: las metas quedan pendientes. Lo logrado vuelve a preguntarse a los 1, 3, 7, 16 y 35 días.

Todas las decisiones, rama por rama, están en el [árbol de decisiones](docs/arbol-de-decisiones.md).

## Agentes

| Agente | Qué hace | Equivalente en Gemini Notebook |
|---|---|---|
| Tutor (la skill `estudiar`) | Conversa: pregunta, da pistas, no da la respuesta | Learning Guide |
| `lector-de-fuentes` | Indexa tus PDF y apuntes con páginas | Fuentes y citas |
| `planificador` | Secciones, metas y criterios | Objetivos y lecciones |
| `bibliotecario` | Busca lecturas y clases universitarias de YouTube, y comprueba que existen | Búsqueda de fuentes |
| `evaluador` | Diagnóstico y cierre de sección | Test de diagnóstico |
| `repasador` | Tarjetas y cuestionarios | Tarjetas y cuestionarios |

El tutor es la conversación principal porque un subagente no puede dialogar contigo. El evaluador va aparte para que no le influyan las pistas que ya recibiste. El avance lo lleva un script, `cuaderno.py`, y no un agente: contar y calcular fechas no debe depender de un modelo.

Fuera de esta versión: resúmenes de audio y vídeo, conversación por voz e interfaz propia.

## Desarrollo

```bash
python3 -m unittest discover tests
claude plugin validate .
claude --plugin-dir .
```
