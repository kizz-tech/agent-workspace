# Create a project

Result — a new project with an entry, a check and a record in the registry.
When needed: an application, service, library or standalone material is created.
Connecting an existing area — [onboarding](onboarding.md).

1. Establish the result, the consumer and the owner. If no code is needed, record the subject
   and the owner in the [project](../project.md), open a [case](../cases/README.md) and continue
   by the task's route; this process ends here.
2. Choose the placement. A product part — `projects/<id>`, small code of the workspace itself — `tools/`. A separate repository — only with a named
   reason; take a significant choice through [design](decision-design.md).
3. Create `AGENTS.md` by the [entry contract](../standards/structure.md#workspace-and-projects)
   and `CLAUDE.md` with `@AGENTS.md`.
4. Build a minimal skeleton by the [architecture](../standards/architecture.md): for
   an application — one subject module, one scenario and a passing check.
5. For a part in `projects/<id>` perform [adding a part](../projects/README.md#add-a-part).
   The check of the workspace's own code goes into the root `checks` with the owner `workspace`.
6. Run `./tools/workspace check` and `./tools/workspace verify`; `./tools/workspace doctor`
   shows the prerequisites. Outcome: the checks pass.
7. If a commit or push is assigned, continue with [delivery](delivery.md);
   otherwise [finalize](shared/finalize.md).
