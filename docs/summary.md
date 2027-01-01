# What this skill does

Socratic Notebook turns Claude into a tutor that teaches by asking. You choose a topic, and instead of explaining it to you, the tutor asks one question at a time until you can explain it yourself. It works for any topic, with or without your own sources, and replies in the language you write in.

## What a study path looks like

1. **You set the topic.** You say why you are studying it, the exam date if there is one, what you already know, how much time you have, and share any PDFs or notes.
2. **You get a map.** The topic is divided into sections. Each has goals, readings with the exact chapter or page, and university lectures on YouTube when a verified one exists. You can change the map.
3. **A short diagnostic** finds what you already know, so you do not repeat it. If you do not understand a question, the tutor rewords it; if you still do not know, the diagnostic stops there and you start studying.
4. **You work through each section by answering.** If you get stuck, you receive hints that help a little more each time. If you ask for the solution, you first see a similar example; if you still want it, the tutor shows it, but that goal does not count as mastered.
5. **You close the section without hints.** A separate evaluator, which has not seen the help you received, decides whether you meet each goal.
6. **What you master comes back** for review after 1, 3, 7, 16 and 35 days.

## Goals are suggested

If you have not met every goal, the tutor tells you what is missing and what to reread, and recommends staying a little longer. You can move on anyway. Those goals stay open, and you can return to them.

## Several subjects, each with its exam

Each subject keeps its own plan, progress and exam date. The overview lists them with the nearest exam first: days left, goals mastered, goals left per week, reviews due and current section. The tutor suggests which one to study today, and you choose. The weekly pace is simple arithmetic, not a prediction of your result.

A subject studied in another Claude project can appear in the overview through a progress card, a small file without answers. It shows the date it was made, and you replace it to update it.

## Who does what

| Agent | Role |
|---|---|
| Tutor | Asks the questions and gives the hints |
| Source reader | Indexes your material with page numbers |
| Planner | Divides the topic into sections with goals |
| Librarian | Finds readings and lectures, and checks that they exist |
| Evaluator | Decides whether a goal is met |
| Review maker | Creates flashcards and quizzes |

## What it does not do

- It does not create audio or video overviews, or hold voice conversations.
- It cannot watch videos. It chooses lectures from official course pages, and leaves a section without a video if it cannot verify one.
- It works inside Claude and has no interface of its own.

See the [decision tree](decision-tree.md) for every branch, and the [README](../README.md) to install it.
