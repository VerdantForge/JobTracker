# System Patterns

## Architecture Overview

JobTracker follows Domain-Driven Design (DDD) principles with clean architecture layers and comprehensive audit trails. The system is designed for multi-tenant collaboration with clear separation between public and organization-scoped data.

## Multi-Tenant Architecture

### Visibility Model
The system implements a two-tier visibility model:

1. **Public (Globally Visible)**
   - Ingested `Company` records
   - Public `JobPosting` records
   - Accessible to all users across organizations

2. **Organization-Scoped**
   - User-created `JobPosting`s
   - `Application`s, `Conversation`s, `Attachment`s
   - All enrichment artifacts
   - Every entity carries `OrganizationId`

### Authorization Pattern
- Users belong to multiple organizations via `UserOrganization` membership records
- Users can only mutate entities within organizations they're members of
- Public entities are read-only for all users
- Future: Row-level policies and Attribute-Based Access Control (ABAC)

## Core Entity Relationships

### Primary Aggregates

#### JobPosting Aggregate
```
JobPosting (1) ── (M) Application
JobPosting (M) ── (1) Company
```

#### Application Aggregate
```
Application (1) ── (M) ApplicationQuestion
Application (1) ── (M) Conversation
Application (1) ── (M) ApplicationStatusEvent
Application (M) ── (M) Attachment (via AttachmentLink)
```

#### Conversation Aggregate
```
Conversation (1) ── (M) Message
```

#### Organization Aggregate
```
Organization (M) ── (M) User (via UserOrganization)
```

### Cross-Cutting Relationships
```
Company (1) ── (M) Contact
Entity (1) ── (M) EventLog
Attachment (M) ── (M) Entity (via AttachmentLink)
```

## Key Design Patterns

### Audit & Provenance Pattern
- **Immutable Events**: `ApplicationStatusEvent` provides append-only status transitions
- **Event Sourcing**: Application aggregate suitable for event sourcing
- **Generic Auditing**: `EventLog` for extensible audit trails
- **AI Provenance**: `GeneratedBy` field tracks Human vs AI contributions
- **Confidence Scoring**: Optional confidence scores for AI-generated content

### Soft Deletion Pattern
All mutable entities include:
- `CreatedAt` / `UpdatedAt` timestamps
- Optional `ArchivedAt` for soft deletion
- Maintains referential integrity while hiding deleted records

### Value Object Pattern
Structured types embedded within entities:
- `ExternalId { System, Value }` - External system references
- `LanguageRequirement { LanguageCode, Level }` - Language skills
- `SalaryRange { Min, Max, Currency, Period }` - Compensation data

### Assignment & Workflow Pattern
- `Application.AssignedToUserId` enables workflow routing
- Supports AI → Human handoff patterns
- Initial AI drafting followed by human submission
- Clear ownership and responsibility tracking

## Domain Enumerations

### Application Flow
- `ApplicationStatus`: Draft → Preparing → Submitted → Screening → Interviewing → Offer → {Hired|Rejected|Withdrawn}
- `ApplicationType`: LinkedInEasyApply, ExternalPortal, InternalATS, GenericForm

### Communication
- `ConversationType`: General, Interview, OfferNegotiation, FollowUp
- `Channel`: Email, LinkedIn, PhoneCall, InPerson, Chat, System

### Content Management
- `AttachmentType`: Resume, CoverLetter, Portfolio, Transcript, Other
- `GeneratedBy`: Human, AI (with optional confidence scores)

### Employment
- `ContractType`: Permanent, Internship, Contractor, FixedTerm
- `LanguageLevel`: Basic, Conversational, Professional, Native

## Data Consistency Patterns

### Normalized Audit Trail
- Status transitions stored as immutable events
- Message history maintained chronologically
- Attachment relationships via junction table
- Separate enrichment events rather than mutating base entities

### Embedded Value Objects
- Language requirements stored inline for developer ergonomics
- External IDs embedded for simplified querying
- Salary ranges kept as structured data within entities

## Performance Considerations

### Indexing Strategy
- High write volume expected in `Message` and `EventLog`
- Key indexes: `(ConversationId, SentAt)`, `(EntityType, EntityId, OccurredAt)`
- Organization-scoped queries need `OrganizationId` indexes

### Storage Patterns
- `Attachment` content stored out-of-band (object storage)
- Immutable URI + Hash for integrity verification
- Large content referenced, not embedded

### Scaling Patterns
- Append-only event streams for status transitions
- Suitable for event sourcing of Application aggregate
- Conversation/Message pattern supports high communication volume

## AI Integration Patterns

### Provenance Tracking
- `GeneratedBy` enum on content entities
- Optional `ConfidenceScore` for AI confidence levels
- `Provenance` metadata field for detailed tracking
- Clear separation of AI vs human contributions

### Workflow Integration
- AI can generate initial content (Messages, Attachments, Answers)
- Human oversight and approval before submission
- Assignment model supports routing between AI and humans
- Future: Scoring agents for application enrichment

## Future Architecture Considerations

### Privacy & Compliance
- Encryption at rest for Contact and Message content
- Consent and lawful basis tracking for Contact data
- PII handling and data protection compliance

### Search & Discovery
- Projection tables or external search service
- Full-text search on descriptions and content
- Advanced filtering and faceted search

### Deduplication
- Company and JobPosting deduplication handled upstream
- Ingestion pipeline responsibility
- Clean separation from core application logic

### Localization
- Multi-language description support
- Fallback strategy for missing translations
- Cultural adaptation of content and workflows
