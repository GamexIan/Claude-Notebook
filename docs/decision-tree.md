# Study decision tree

What happens from the moment you choose a topic until you master it. Yellow: a decision. Blue: what happens. Green: a start, an end or a jump to another part.

## 1. Set up the topic

```mermaid
flowchart TD
A(["You write a topic, or continue"]):::jump --> B{Is there already a notebook?}:::decision
B -- No --> C["You give purpose, level, time and sources"]:::step
C --> D{Do you have PDFs or notes?}:::decision
D -- Yes --> E["Source reader: indexes them with pages"]:::step --> F
D -- No --> F["Planner: sections and goals<br/>Librarian: readings and videos"]:::step
F --> G{Are you happy with the map?}:::decision
G -- No, change it --> F
G -- Yes --> H["Diagnostic: 3 to 5 questions, no hints.<br/>What you already know is mastered.<br/>If you do not know one, it stops there"]:::step
B -- Yes, one --> I{Any reviews due today?}:::decision
B -- Yes, several --> P["Overview: nearest exam first.<br/>The tutor suggests a subject, you choose"]:::step --> I
H --> I
I -- Yes --> R([Go to 4. Review]):::jump
I -- No --> S([Go to 2. Study the section]):::jump
classDef decision fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef step fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef jump fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 2. Study the section

```mermaid
flowchart TD
K["Section goals, reading and video"]:::step --> L["The tutor asks a question"]:::step
L --> M{How do you answer?}:::decision
M -- Wrong or stuck --> N{Any hints left?}:::decision
N -- "Yes" --> O["One more hint, out of 5,<br/>and another question"]:::step
N -- "No" --> Q["Find the missing foundation.<br/>The goal stays in focus"]:::step
M -- Well --> U["You explain it in your own words<br/>or in a new case"]:::step
M -- You ask for the solution --> T["A similar example, solved.<br/>If you insist, the solution:<br/>the goal is shown, not mastered"]:::step
Q --> V{Any goals left to work on?}:::decision
U --> V
T --> V
V -- Yes --> L2([Another question]):::jump
V -- No --> W([Go to 3. Close the section]):::jump
classDef decision fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef step fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef jump fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 3. Close the section

```mermaid
flowchart TD
W["One new question per open goal, no hints"]:::step --> X{"Evaluator: are all goals met?"}:::decision
X -- Yes --> AB["You sum up the section in one sentence"]:::step
X -- No --> Y["You hear what is missing and what to reread.<br/>The tutor recommends staying"]:::step
Y --> Z{Stay or move on?}:::decision
Z -- Stay --> B2([Back to 2. Study]):::jump
Z -- Move on --> AA["Those goals stay open"]:::step
AA --> AC{Any sections left?}:::decision
AB --> AC
AC -- Yes --> N1([Next section: reviews due, then 2]):::jump
AC -- No --> AD([Plan finished: only reviews remain]):::jump
classDef decision fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef step fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef jump fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## 4. Review

```mermaid
flowchart TD
J["New variant of a mastered goal, no hints"]:::step --> AE{"Evaluator: is it met?"}:::decision
AE -- Yes --> AF["The next review moves further away:<br/>1, 3, 7, 16 and 35 days"]:::step
AE -- No --> AG["The goal is back in focus<br/>and you work on it again"]:::step
AF --> P{Any of the plan left to study?}:::decision
P -- Yes --> V2([Go to 2. Study the section]):::jump
P -- No --> FN([Until the next review]):::jump
AG --> V3([Back to 2. Study]):::jump
classDef decision fill:#fff3d6,stroke:#b7791f,color:#3b2a06
classDef step fill:#eaf1fb,stroke:#3b6ea8,color:#12263f
classDef jump fill:#e3f4e8,stroke:#2f7d4f,color:#10331f
```

## What never changes

- The tutor asks one question per message and does not volunteer the answer.
- Only the evaluator marks a goal as mastered, and only if you meet it without hints.
- Goals are suggested: you can always move on to the next section. Whatever is missing stays open.
- You can stop at any time; "continue" picks up the section you were in.
