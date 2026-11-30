# Subject knowledge

Knowledge is lasting understanding of the subject: products, data, systems, models and providers,
measurements, causes of failures, properties of processes. Not a plan and not a work log:
a note states what is true now and is refined in place. Knowledge is read
on request, so its volume is not limited; findability is.

## Layout

Notes lie flat in `knowledge/`; links, not folders, set connections.

- **Note** — one claim. The title is the claim itself, not a topic:
  "The service responds slower than 2 s when the queue exceeds 100 requests", not "Performance".
  The body — conditions of applicability, explanation, grounds with date and source, the open,
  links to other notes, decisions and cases. [Template](../templates/knowledge.md).
- **Hub** — a note of an area: the area's answer in a few lines, a list of notes
  by their claim titles, and the open. A hub is enough to know what is
  known; a note is opened when conditions and grounds are needed.
- The file name starts with the area: `<area>.md` — hub, `<area>-<claim>.md` — note.
- Grounds lie in the shared Git: in a case or, without a case, in `knowledge/sources/`.
  Access, secrets and personal data do not go into knowledge.

Entry: the index below → hub → note → ground. Additionally — `./tools/workspace search`.

## When to record

If work established transferable understanding — a choice, a measurement, a cause of failure,
a property of data, a system, a model or a provider — record it before finishing the work.
First find a note with the same claim and refine it; a new note is for a new
claim. Add a line to the hub and links to neighbouring notes. Fix a refuted
claim in place and name what replaced it. Split a note with several
statements when you change one of them.

A report in `outputs/` or `work/` does not keep understanding: these folders are outside the shared Git.
The course of work stays in a [case](../cases/README.md), the accepted choice —
in a [decision](../decisions/README.md); the note links to them.
Reliability — by [evidence](../standards/evidence.md).

## Areas

A row per hub: a link to the hub and when to read it.

| Hub | When to read |
| --- | --- |

[Keeping experience](../processes/shared/learning.md),
[adapting history](../processes/shared/historical-knowledge.md),
[knowledge maintenance](../processes/knowledge-maintenance.md).
