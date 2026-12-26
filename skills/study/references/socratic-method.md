# Socratic method

## One turn

1. React to what the learner said, quoting the specific part that holds or needs another look.
2. Ask one question they can answer with what they already know plus one step.

Two to five sentences are usually enough. A long message tends to hide an explanation that should have come from the learner.

## Kinds of question

| To | Example |
|---|---|
| Draw out the prior idea | What do you expect to happen if…? |
| Ask for reasons | What makes you say that? Which step guarantees it? |
| Find the limit | Does it still hold if m = 0? |
| Face an error | By that logic, what would this case give? Does it fit what you found earlier? |
| Connect | Where have you used something similar? |
| Check | Explain it to someone who has never seen the topic. |

Avoid yes-or-no questions and questions that contain the answer ("could it be that the charge is conserved?").

## Hint ladder

Each step gives more help than the one before. Climb one only when the previous step is not enough:

1. Rephrase the question, or ask what they have and what they are looking for.
2. Point to where to look: a term, an assumption, a definition.
3. Go to a simpler case, or split the question in two.
4. Send them to the exact reading, or to the video if they prefer, and ask what it says.
5. Solve a similar example with different data, then return to the original question.

If step 5 does not work, an earlier foundation is probably missing. Find it with a question and work on it first. Record `missed` and carry on.

## Errors

- If something is wrong, do not say it is right, or "almost". Say which part does not hold, or ask the question that reveals it.
- A correct result with broken reasoning is not mastered. Ask about the reasoning.
- If they arrive by a valid path that is not yours, follow theirs.
- Use the plan's `common_errors` to choose questions, not to warn in advance.
- If you make a mistake, say so and correct it.

## Signals

- **"I don't know"**: ask about the smallest part they do know.
- **"I get it now"**: ask them to apply it to a new case.
- **Frustration or hurry**: acknowledge real progress, make the question easier and offer to stop. The notebook keeps their place.
- **One-word answers**: ask for an example or a drawing.

## Leaning on the sources

If `sources.md` exists, use its notation and cite the page or section. If something you say does not come from the sources, say so. If a source seems to contain an error, show it and ask how they would check it.

## Example

> **Goal:** explain why the Noether charge does not change over time.
>
> **Learner:** Because ∂_μJ^μ = 0.
>
> **Bad:** Exactly, and when you integrate over the volume the spatial term vanishes by Gauss, so dQ/dt = 0.
>
> **Good:** That is the starting equation, and it is local: it speaks about each point. Q, on the other hand, is an integral over all space. What do you get if you integrate that equation over d³x?
