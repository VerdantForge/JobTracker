# Copilot Project Instructions

These instructions help AI coding agents work effectively in this repository.
Keep responses concise and apply the patterns below.

## Project Snapshot (Current State)
- Tech stack: .NET 9 (ASP.NET Core minimal API). Single project: `JobTracker.csproj`.
- Current code is default weather forecast sample (`Program.cs`) + a comprehensive domain model specification in `README.md`.
- No persistence layer, migrations, tests, or auth implemented yet.
- Primary source of truth for future implementation details: Data Model section in `README.md`.

## Near-Term Architectural Intent
Implement a multi-tenant REST (and later OpenAPI/SDK) backend reflecting entities: JobPosting, Company, Contact, User, Organization, Membership, Application, ApplicationQuestion, Attachment (+ link), Conversation, Message, ApplicationStatusEvent, EventLog, value objects (ExternalId, LanguageRequirement, SalaryRange).

## Conventions To Adopt
- Use C# 13 / .NET 9 minimal APIs initially; graduate to feature folders per aggregate as code grows (`/Features/<Entity>/` with Request, Response DTOs, Validators, Handlers).
- Suffix DTOs with `Dto` only when necessary; prefer concise names in API surface (e.g., `ApplicationRequest`).
- Return RFC 7807 problem details for errors (use `Results.Problem`).
- Soft delete via `ArchivedAt` (nullable DateTime) rather than boolean flags.
- Append-only audit/event tables: do not UPDATE historical records (ApplicationStatusEvent, EventLog, Message).
- Keep value objects immutable (records) with validation in factory methods.

## Data & Persistence (Planned)
- Likely EF Core with fluent configuration; each aggregate root gets its own configuration class in `Persistence/Configurations`.
- Composite indexes anticipated: `(ConversationId, SentAt)`, `(EntityType, EntityId, OccurredAt)`, `(ApplicationId, ChangedAt)`.
- Many-to-many: `UserOrganization` explicit join entity.
- Multi-tenancy: add `OrganizationId` shadow property filters on scoped entities. Public entities have NULL OrganizationId.

## API Design Guidelines
- Route group per aggregate: `/api/job-postings`, `/api/applications/{id}/status`, `/api/conversations/{id}/messages`.
- Use `MapGroup` for versioning and tags; annotate for OpenAPI once endpoints solidify.
- Status transitions: POST `/api/applications/{id}/status-events` (body: toStatus, reason) → creates ApplicationStatusEvent and updates Application.Status in a transaction.
- List endpoints should accept pagination (`page`, `pageSize`), filtering by OrganizationId (if applicable).
- Provide idempotency for ingestion-created public JobPostings via ExternalIds (client supplies system+value pair). Upsert pattern: hash on (system,value).

## AI / Automation Fields
- Whenever creating AI-generated content (Message, Attachment, Answer), set `GeneratedBy = AI` and include optional provenance / confidence JSON payload.
- Do not overwrite original human-authored content; append events or messages.

## Validation & Error Patterns
- Validate enums and required fields early; respond with 400 + problem details specifying `invalid_fields` extension.
- Enforce uniqueness: a user may create multiple Applications per JobPosting but each has its own Title; consider uniqueness on (JobPostingId, ApplicantUserId, Title).

## Testing (To Introduce)
- Start with lightweight unit tests in `tests/JobTracker.Tests/` focusing on value object validation and status transition logic.
- Introduce minimal integration tests using `WebApplicationFactory` once endpoints exist.

## Incremental Implementation Order (Suggested for Agents)
1. Scaffold basic domain record types + DbContext + configurations (no endpoints).
2. Implement JobPosting CRUD (public vs org-scoped logic).
3. Add Application + status event handling (transactional update + append event).
4. Add Conversation + Message endpoints.
5. Add auditing (EventLog middleware/service) and soft delete behavior.
6. Add Attachment handling (metadata + external storage placeholder).

## Style & Practical Notes
- Nullable reference types enabled; treat warnings as design feedback.
- Prefer `DateTimeOffset` over `DateTime` for CreatedAt/UpdatedAt where user input is involved; UTC for system timestamps.
- Keep `record` types for value objects and immutable responses; use classes for EF entities if needed due to proxying.
- Keep files small & focused; one entity/config per file.

## When Unsure
- Derive intent from `README.md` data model; do not invent entities or fields absent there.
- Ask for clarification before introducing cross-cutting tech (caching, messaging buses, etc.).

## Non-Goals Right Now
- No front-end code, no authentication provider integration, no search indexing, no background processing.

(End of instructions)
