# Formato del cuaderno

## plan.json

```json
{
  "tema": "Teorema de Noether",
  "objetivo": "Examen escrito de dos horas",
  "nivel": "Conoce mecánica lagrangiana",
  "minutos_por_sesion": 120,
  "secciones": [
    {
      "id": "1",
      "titulo": "Simetrías",
      "idea": "La idea de la sección en una o dos frases.",
      "metas": [
        {
          "id": "1.1",
          "texto": "Distinguir δφ(x) de φ'(x') − φ(x)",
          "criterio": "Define ambas y explica por qué la segunda es cero para un escalar"
        }
      ],
      "errores_tipicos": ["Confundir las dos variaciones"],
      "lecturas": [
        {
          "referencia": "Lancaster y Blundell, Quantum Field Theory for the Gifted Amateur",
          "donde": "10.1–10.4",
          "para": "1.1",
          "comprobada": "https://… o apuntes.pdf, p. 17"
        }
      ],
      "videos": [
        {
          "titulo": "Lecture 2: Symmetries and Conservation Laws",
          "profesor": "Hong Liu",
          "institucion": "MIT",
          "url": "https://www.youtube.com/watch?v=a2mMA4M-V9M",
          "idioma": "inglés",
          "cubre": "Teorema de Noether con su demostración",
          "para": "1",
          "aviso": "Usa la métrica (−, +, +, +)",
          "comprobada": "https://ocw.mit.edu/…"
        }
      ]
    }
  ]
}
```

- Los `id` son únicos y no se reutilizan: el avance se guarda por `id`.
- `texto` empieza por un verbo que se pueda observar (deducir, calcular, comparar). "Entender" o "conocer" no sirven.
- `texto` se enseña desde el principio, así que no contiene la respuesta.
- `idea` es la conclusión de la sección: se comenta al cerrarla, no antes.
- `criterio` dice qué debe contener una respuesta buena. Es para el tutor y el evaluador, no se muestra.
- `para` es el `id` de la meta a la que ayuda la lectura, o el de la sección.
- `comprobada` es el enlace o la fuente donde se verificó que existe y que trata eso. En una lectura, vacío significa sin comprobar, y así se le dice a quien aprende. En un vídeo es obligatorio: sin comprobar no se incluye.
- `videos` son clases de YouTube de nivel universitario. `para` funciona igual que en las lecturas. `cubre` dice qué trata, según la fuente de `comprobada`. `aviso` es opcional: diferencias de notación, de nivel o partes que no cubre.

## Estados de una meta

| Resultado registrado | Estado | Qué pasa |
|---|---|---|
| — | `sin_empezar` | |
| `sin_ayuda` | `lograda` | Repasos a los 1, 3, 7, 16 y 35 días |
| `con_pistas`, `no` | `en_foco` | Sale de los repasos hasta lograrla |
| `vista` | `vista` | Se vio la solución; hay que lograr una variante |
