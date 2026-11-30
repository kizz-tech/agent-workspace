# Application code architecture

When needed: application code is designed, created or changed.

The base of a new business application is a modular monolith, a domain model,
use cases and dependencies on internal contracts. This is the workspace's default choice;
the project's current decisions keep their scope. Activity without code
does not need program layers.

[Change](../processes/engineering.md) and [choosing a solution](../processes/decision-design.md)
are described in the processes; [SOLID, KISS, DRY and other principles](principles.md) — in a separate standard.

## Responsibility and dependencies

The direction of dependencies refers to source code, not to the order of calls.

| Part | Responsibility | Boundary |
| --- | --- | --- |
| Domain | Domain rules, states, transitions | No Application, HTTP, ORM, SDK or DI container |
| Application | Use cases: authority of the operation, coordination, result and failures | Depends on the model and internal ports, no concrete infrastructure |
| Inbound adapter | HTTP, worker, CLI or UI → scenario input; result → external format | Depends on Application; does not copy the scenario's rules |
| Outbound adapter | Storage, external API, publication; translation of technical formats and errors | Implements an internal port, depends on it and on its owner's types |
| Composition Root | Choice of implementations, configuration and lifetimes | Depends on Application and adapters; the container is not passed into business execution |

The call `HTTP → UseCase → port → SQL adapter` does not change the direction of dependencies:
Application knows the port, not the SQL class. HTTP/ORM/SDK types stay outside.
The input contract belongs to the scenario; the outbound port — to the internal consumer,
usually Application. A `ports/` folder does not change the owner of the contract.

## Scenarios and services

A new scenario is `ConfirmReservationUseCase.execute(input)`: one complete goal,
one public execution entry, an explicit result, dependencies from outside. Case and
the async suffix follow the language; a function can express the same contract without a class.

A use case coordinates the model; a shared domain rule has one owner.
Authorization of an operation applies to all entries, including a worker.
Unrelated scenarios are not collected into a shared `ApplicationService`.
A Domain Service expresses a rule without a natural place in an entity or value object;
a narrow infrastructure service or a cohesive facade is acceptable.

Established names `Command`, `Query`, `Workflow` are kept.
A shared base UseCase, a mediator and an interface for every class are not part of the base.

## Two placements of the same boundaries

Layers sit inside domain modules; module names reflect their capabilities.
The expanded placement fits a larger volume, the compact one — a small one.

| Module part | Expanded | Compact |
| --- | --- | --- |
| Model | `domain/` | `domain/` |
| Scenarios | `application/` | `application/` |
| Contracts | `application/ports/`; domain ones — in Domain | `ports/` or next to the internal consumer |
| Inbound adapters | `interfaces/` or `endpoints/` | `adapters/` |
| Outbound adapters | `infrastructure/<capability>/` | The same `adapters/` |
| Assembly | External host/bootstrap | External host/bootstrap |

In the compact `adapters/` HTTP, worker and repository sit together,
without a mandatory split into `incoming/` and `outgoing/`. Roles and dependencies are kept.
`interfaces/` in the table is the inbound layer; `application/interfaces/` may denote ports.
Empty folders and separate assemblies for the sake of the scheme are not needed.

Contracts are named by capability: `UserRepository`, `BalanceReader`, `PaymentGateway`.
An implementation refines the mechanism: `SqlUserRepository`. Several implementations can be collected
in `infrastructure/user_repository/`; for one a file is enough. A universal
`Repository<T>` does not replace a domain contract.

## Modules, data and consistency

- A module owns the rules and the change of data. Others use its public
  contract, without access to private tables, ORM models and classes. A shared DB is acceptable.
- A suitable public API is used directly when there are no cycles.
  A port and translation are needed for differing models or isolation; an ACL is not required for every call.
  Integration events have a public contract and do not expose the internal model.
- A Shared Kernel contains shared stable meaning, not all repeating types.
- A context, a module, an aggregate and a deployment unit are different boundaries.
  An aggregate boundary is determined by invariants; the root manages state changes.
  A small project may need only one context.
- For an important invariant the acceptable intermediate states, concurrency
  and retry are defined. A local transaction can span several modules, but not external effects.
  Outbox, idempotency and compensation are chosen by the needed guarantee; by themselves they do not give exactly-once.
- Extracting a service is justified by isolation, scaling, independent delivery
  or operational ownership; the mere presence of a bounded context is not enough.

## Model depth and frontend

Model depth follows the rules: a simple CRUD allows a simple scenario through
a storage port. Rich aggregates, CQRS and event sourcing appear on demand.
The frontend owns presentation, interaction and local state;
its model does not have to copy the backend. Input validation and a hidden button
do not replace protection of the operation at the authoritative owner. An offline mode has
an explicit contract of authority and conflict resolution.

## Verifiability

Proof for a changed boundary: acceptable imports without cycles;
the scenario and its significant failures without UI/DB/network with stub outbound ports;
the contract of the real adapter; assembly and lifetimes of dependencies.
Storage and concurrency invariants are checked on the real mechanism.
