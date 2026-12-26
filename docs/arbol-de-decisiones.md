# Árbol de decisiones del estudio

Qué pasa desde que eliges un tema hasta que lo dominas. Amarillo: una decisión. Azul: lo que ocurre. Verde: inicio, final o salto a otra parte.

## 1. Preparar el tema

```mermaid
flowchart TD
A([Escribes un tema o «continuar»]):::fin --> B{¿Ya hay un cuaderno?}:::dec
B -- No --> C["Dices objetivo, nivel, tiempo y fuentes"]:::paso
C --> D{¿Tienes PDF o apuntes?}:::dec
D -- Sí --> E["Lector de fuentes: los indexa con páginas"]:::paso --> F
D -- No --> F["Planificador: secciones y metas<br/>Bibliotecario: lecturas y vídeos"]:::paso
F --> G{¿Te convence el mapa?}:::dec
G -- No, cámbialo --> F
G -- Sí --> H["Diagnóstico: 3 a 5 preguntas sin pistas.<br/>Lo que ya sabes queda logrado"]:::paso
B -- Sí --> I{¿Hay repasos para hoy?}:::dec
H --> I
I -- Sí --> R([Ir a 4. Repasar]):::fin
I -- No --> S([Ir a 2. Estudiar la sección]):::fin
classDef dec fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef paso fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef fin fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 2. Estudiar la sección

```mermaid
flowchart TD
K["Metas de la sección, lectura y vídeo"]:::paso --> L["El tutor hace una pregunta"]:::paso
L --> M{¿Cómo respondes?}:::dec
M -- Error o atasco --> N{¿Quedan pistas?}:::dec
N -- "Sí" --> O["Una pista más, de 5 posibles,<br/>y otra pregunta"]:::paso
N -- "No" --> Q["Se busca la base que falta.<br/>La meta queda «en foco»"]:::paso
M -- Bien --> U["Lo explicas con tus palabras<br/>o en un caso nuevo"]:::paso
M -- Pides la solución --> T["Ejemplo parecido resuelto.<br/>Si insistes, la solución:<br/>la meta queda «vista», no lograda"]:::paso
Q --> V{¿Quedan metas por trabajar?}:::dec
U --> V
T --> V
V -- Sí --> L2([Otra pregunta]):::fin
V -- No --> W([Ir a 3. Cerrar la sección]):::fin
classDef dec fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef paso fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef fin fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 3. Cerrar la sección

```mermaid
flowchart TD
W["Una pregunta nueva por meta pendiente, sin pistas"]:::paso --> X{"Evaluador: ¿cumples todas las metas?"}:::dec
X -- Sí --> AB["Resumes la sección en una frase"]:::paso
X -- No --> Y["Te dice qué falta y qué releer.<br/>Te recomienda seguir"]:::paso
Y --> Z{¿Sigues o pasas igual?}:::dec
Z -- Sigo --> B2([Volver a 2. Estudiar]):::fin
Z -- Paso igual --> AA["Las metas quedan pendientes"]:::paso
AA --> AC{¿Quedan secciones?}:::dec
AB --> AC
AC -- Sí --> N1([Siguiente sección: repasos de hoy y a 2]):::fin
AC -- No --> AD([Plan terminado: solo quedan repasos]):::fin
classDef dec fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef paso fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef fin fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 4. Repasar

```mermaid
flowchart TD
J["Variante nueva de una meta lograda, sin pistas"]:::paso --> AE{"Evaluador: ¿la cumples?"}:::dec
AE -- Sí --> AF["Se aleja el próximo repaso:<br/>1, 3, 7, 16 y 35 días"]:::paso
AE -- No --> AG["La meta vuelve a «en foco»<br/>y la trabajas de nuevo"]:::paso
AF --> P{¿Queda plan por estudiar?}:::dec
P -- Sí --> V2([Ir a 2. Estudiar la sección]):::fin
P -- No --> FN([Hasta el próximo repaso]):::fin
AG --> V3([Volver a 2. Estudiar]):::fin
classDef dec fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef paso fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef fin fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## Lo que no cambia en ninguna rama

- El tutor hace una sola pregunta por mensaje y no da la respuesta por iniciativa propia.
- Solo el evaluador da una meta por lograda, y solo si la cumples sin pistas.
- Las metas son sugeridas: siempre puedes pasar de sección. Lo que falte queda pendiente.
- Puedes parar cuando quieras; «continuar» retoma la sección en la que estabas.
