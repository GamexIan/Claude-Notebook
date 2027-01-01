# Socratic Notebook

A tutor that teaches by asking. Choose any topic, and instead of explaining it to you, Claude asks one question at a time until you can explain it yourself. It divides the topic into sections with goals, points you to readings and university lectures, gives hints when you are stuck, and checks what you understand before suggesting the next section.

## Examples

- "I want to understand Noether's theorem for an exam. Here are my notes." You get a map of sections built from your notes, a short diagnostic, and then the first question.
- "Help me learn the causes of the French Revolution by asking me questions." The tutor asks for a position, evidence and the best objection, because the topic has no single right answer.
- "Continue my notebook." You pick up the section you were in, starting with any reviews due today.
- "How am I doing in all my subjects?" You see each subject with the days left until its exam, the goals you have mastered and the reviews due, and a suggestion of what to study today.
- "Make flashcards from what I keep getting wrong." You get a file that Anki can import.

## How it works

Each section has a central idea, goals of the form "you should be able to do this without looking", readings with the exact place, and university lectures on YouTube when a verified one exists.

1. The tutor asks, and you do the reasoning. Each hint helps a little more than the last. If you ask for the solution, you first see a similar example. If you still want it, the tutor shows it, but that goal does not count as mastered.
2. To close a section, you answer one new question per goal, without hints. A separate evaluator, which has not seen the help you received, decides whether you meet it.
3. If something is missing, the tutor tells you what to reread, but you can still move on. Those goals stay open.
4. What you master comes back for review after 1, 3, 7, 16 and 35 days.

The tutor replies in the language you write in. More detail: [summary](docs/summary.md) and [decision tree](docs/decision-tree.md).

## Several subjects

Each subject has its own notebook, with its own plan, progress and exam date. Use `progress` to see them all, nearest exam first, and `continue <subject>` to open one. When an exam is over, you can archive the subject.

If you study each subject in a separate Claude project, those projects do not share files. Ask for the subject's **progress card**, a small file without answers, and add it to the project where you want the overview. Cards show the date they were made and do not update themselves, so replace them when you want newer figures.

## Install

In Claude Code:

```text
/plugin marketplace add GamexIan/Claude-Notebook
/plugin install socratic-notebook@socratic-notebook
```

Then start with a topic, or use `continue`, `review` or `progress`, followed by a subject if you have several:

```text
/socratic-notebook:study Noether's theorem
```

It needs Python 3. To try a ready-made plan, copy a folder from `examples/` into `notebooks/` and use `continue`.

## Where it works

- **Claude Code and Cowork** load everything, including the agents below.
- **Claude chat** loads the tutor but not the agents, so the tutor does their work itself. Files may not last between conversations: download your notebook before you leave and attach it when you return.

| Agent | What it does |
|---|---|
| Tutor (the `study` skill) | Talks with you: asks, gives hints, does not volunteer the answer |
| `source-reader` | Indexes your PDFs and notes with page numbers |
| `planner` | Writes the sections, goals and criteria |
| `librarian` | Finds readings and university lectures, and checks that they exist |
| `evaluator` | Prepares the diagnostic and decides whether a goal is met |
| `review-maker` | Creates flashcards and quizzes |

## What it runs and stores

- It runs one local script, `notebook.py`, which uses only the Python standard library and has no network code. It checks the plan, records your progress, and calculates review dates and the days left until each exam.
- It saves your notebook as files in `notebooks/<topic>/`, in the folder where you are working.
- Claude may search the web and open public pages to find and check readings and lectures.
- It has no server, account, analytics or telemetry. See [privacy](PRIVACY.md).

## Limits

It can make mistakes, in a question or in a judgment, so check important facts in the readings. It cannot watch videos: it chooses lectures from official course pages. It does not create audio or video overviews.

## Support

[Open an issue](https://github.com/GamexIan/Claude-Notebook/issues) for problems or suggestions.

## Development

```bash
python3 -m unittest discover tests
claude plugin validate . --profile directory
claude --plugin-dir .
```

## About

Inspired by the Learning Guide in Google's Gemini Notebook. This is an independent project, not affiliated with or endorsed by Google or Anthropic.

[MIT license](LICENSE)
