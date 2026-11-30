# Connect a project area

Result — the owners, boundaries and tools needed for the next real task.
When needed: work in the workspace starts for the first time, or an existing area
or repository is connected. A new repository is created by the [new project process](new-project.md).

## Connection

1. Establish the result, the recipient and significant constraints. If the chosen
   priority changed — refine the [direction](../direction.md).
   For a team workspace clone your company's repository; take the accepted base
   and branch model from `project.md`
   ([personal and shared](../standards/structure.md#personal-and-shared)).
2. Update the [project](../project.md) and the [code owners](../projects/README.md):
   responsibility, addresses, repositories if any, and the available checks;
   fill the empty sections of `project.md` and `direction.md` with real facts.
   Do not fill an unknown setting with a guess.
3. Keep transferable understanding as [knowledge](../knowledge/README.md) notes
   with direct links to the applicable decisions. Adapt the needed past through [history](shared/historical-knowledge.md).
4. Connect the mechanics of the chosen task. In a command's reference name the cwd, parameters,
   environment, access, result and failure; link its owner from `project.md`.
   Keep personal data outside the shared Git.
5. Run `./tools/workspace check` and the owner's needed check; `doctor` shows
   the prerequisites. Unavailable access limits the dependent action.
6. Continue the task by its route; [finalization](shared/finalize.md) keeps the result.
