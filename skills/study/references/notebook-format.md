# Notebook format

## plan.json

```json
{
  "topic": "Noether's theorem",
  "purpose": "Two-hour written exam",
  "level": "Knows Lagrangian mechanics",
  "minutes_per_session": 120,
  "timezone": "Europe/Paris",
  "exam": { "date": "2027-02-04" },
  "sections": [
    {
      "id": "1",
      "title": "Symmetries",
      "idea": "The idea of the section in one or two sentences.",
      "goals": [
        {
          "id": "1.1",
          "text": "Tell δφ(x) apart from φ'(x') − φ(x)",
          "criterion": "Defines both and explains why the second is zero for a scalar"
        }
      ],
      "common_errors": ["Confusing the two variations"],
      "readings": [
        {
          "reference": "Lancaster and Blundell, Quantum Field Theory for the Gifted Amateur",
          "where": "10.1–10.4",
          "for": "1.1",
          "verified": "https://… or notes.pdf, p. 17"
        }
      ],
      "videos": [
        {
          "title": "Lecture 2: Symmetries and Conservation Laws",
          "instructor": "Hong Liu",
          "institution": "MIT",
          "url": "https://www.youtube.com/watch?v=a2mMA4M-V9M",
          "language": "English",
          "covers": "Noether's theorem and its proof",
          "for": "1",
          "note": "Uses the metric (−, +, +, +)",
          "verified": "https://ocw.mit.edu/…"
        }
      ]
    }
  ]
}
```

- `timezone` is the learner's time zone, as an IANA name. It decides which day a result and a review fall on. It is optional: without it, the script uses the computer's date, which may be a day off if the computer runs in another time zone.
- `exam` is optional. Its `date` is written YYYY-MM-DD and is used to show the days left and order the subjects. It does not change the review dates.
- `"archived": true` is optional. It leaves a finished subject out of the overview without deleting it.
- Each `id` is unique and never reused: progress is stored by `id`.
- `text` starts with an observable verb (derive, calculate, compare). "Understand" and "know" do not work. It is shown from the start, so it must not contain the answer.
- `idea` is the conclusion of the section: discuss it when closing the section, not before.
- `criterion` says what a good answer must contain. It is for the tutor and the evaluator, and is not shown.
- `for` is the `id` of the goal that the reading or video helps with, or the `id` of the section.
- `verified` is the link or source where someone confirmed that it exists and covers this. In a reading, empty means unverified, and the learner is told so. In a video it is required: an unverified video is left out.
- `videos` are university-level lectures on YouTube. `covers` says what the lecture is about, according to the source in `verified`. `note` is optional: differences in notation or level, or parts it does not cover.

## Cards

`notebooks/cards/<subject>.json` holds the output of `card` for a subject that is studied in another project: its topic, exam date, number of goals, goals mastered, current section and review dates. It has no criteria, answers or notes. Never edit it: replace it with a newer one. Progress is always recorded in the subject's own notebook.

## States of a goal

| Recorded result | State | What happens |
|---|---|---|
| — | `not_started` | |
| `unaided` | `mastered` | Reviews after 1, 3, 7, 16 and 35 days |
| `with_hints`, `missed` | `in_focus` | Leaves the reviews until it is mastered |
| `shown` | `shown` | The solution was shown; a variant still has to be solved |
