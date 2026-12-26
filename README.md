# Claude Notebook

A Claude Code plugin (`socratic-notebook`) for learning any topic by answering questions, inspired by Gemini Notebook (formerly NotebookLM) and its Learning Guide. It does not hand you the answer: it asks, gives hints, and checks that you understand before suggesting the next section.

New here? Read the [summary](docs/summary.md).

## Install

In Claude Code:

```text
/plugin marketplace add GamexIan/Claude-Notebook
/plugin install socratic-notebook@socratic-notebook
```

It needs Python 3 and, while the repository is private, git access to it.

## Use

```text
/socratic-notebook:study Noether's theorem
/socratic-notebook:study continue
/socratic-notebook:study review
/socratic-notebook:study progress
```

You can provide your own PDFs and notes when you start. The tutor replies in the language you write in. Progress is saved in `notebooks/<topic>/`, in the folder where you open Claude Code, so each person keeps their own notebooks on their own computer.

There are two example plans, one on physics (`examples/qft-noether`) and one on history (`examples/french-revolution`). To try one, copy its folder into `notebooks/` and use `continue`.

## How you move forward

Each section has a central idea, goals of the form "you should be able to do this without looking", readings with the exact place, and university lectures on YouTube. To close a section you answer one new question per goal, without hints. If you meet them, you move on. If not, the tutor tells you what is missing and what to reread, but **you can still move on**: the goals stay open. What you master comes back for review after 1, 3, 7, 16 and 35 days.

Every decision, branch by branch, is in the [decision tree](docs/decision-tree.md).

## Agents

| Agent | What it does | Counterpart in Gemini Notebook |
|---|---|---|
| Tutor (the `study` skill) | Talks with you: asks, gives hints, does not give the answer | Learning Guide |
| `source-reader` | Indexes your PDFs and notes with page numbers | Sources and citations |
| `planner` | Sections, goals and criteria | Learning objectives and lessons |
| `librarian` | Finds readings and university lectures on YouTube, and checks that they exist | Source discovery |
| `evaluator` | Diagnostic and section checks | Diagnostic quiz |
| `review-maker` | Flashcards and quizzes | Flashcards and quizzes |

The tutor is the main conversation because a subagent cannot hold a dialogue with you. The evaluator is separate so that the hints you received do not influence it. Progress is kept by a script, `notebook.py`, rather than an agent: counting and calculating dates should not depend on a model.

Not in this version: audio and video overviews, voice conversation, and an interface of its own.

## Development

```bash
python3 -m unittest discover tests
claude plugin validate .
claude --plugin-dir .
```
