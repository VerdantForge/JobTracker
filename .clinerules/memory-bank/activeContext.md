# Active Context

## Current Work Focus

The project is currently in an early implementation phase with basic entity structure established but significant portions of the comprehensive data model still need to be implemented. The current focus is on building out the full entity model as specified in the README.md.

## Recent Changes

### Entity Model Implementation
- **Basic Entities**: Implemented foundational entities (User, Company, JobPosting, JobApplication)
- **Value Objects**: Created core value objects (SalaryRange, LanguageRequirement, ExternalId)
- **Database Setup**: PostgreSQL integration with Entity Framework Core
- **Migration System**: Initial database migration created and applied

### API Structure
- **Controllers**: Basic CRUD controllers for Users, Companies, JobPostings, and JobApplications
- **DTOs**: Data transfer objects for API communication
- **Mappings**: Entity to DTO conversion extensions
- **Documentation**: Swagger/OpenAPI integration working

### Development Environment
- **Debugging Support**: Full VS Code debugging configuration
- **Testing Framework**: xUnit test setup with PostgreSQL fixture
- **Client Application**: React frontend in JobTracker.Client/ directory

## Current Implementation Status

### ✅ Completed Components
- **Core Framework**: .NET 8.0 Web API with Entity Framework Core
- **Basic Entities**: User, Company, JobPosting, JobApplication (simplified versions)
- **Value Objects**: SalaryRange, LanguageRequirement, ExternalId
- **Database Integration**: PostgreSQL with EF Core migrations
- **API Documentation**: Swagger UI and OpenAPI generation
- **Development Tooling**: VS Code debugging, testing framework
- **Client Foundation**: React application structure

### 🚧 In Progress
- **Entity Model Expansion**: Need to implement full comprehensive model from README
- **Multi-tenant Architecture**: Organization and UserOrganization entities missing
- **Audit & Provenance**: ApplicationStatusEvent, EventLog, Message entities missing
- **Communication System**: Conversation, Message entities not implemented
- **Attachment System**: Attachment, AttachmentLink entities missing

### ❌ Not Started
- **Authorization System**: Multi-tenant access control
- **AI Integration**: GeneratedBy fields and provenance tracking
- **Workflow Management**: Assignment and status transition logic
- **External Integrations**: JobUp ingestor, object storage
- **Advanced Features**: Search, analytics, reporting

## Key Architectural Decisions

### Database Strategy
- **PostgreSQL Production**: Using PostgreSQL for production via Docker Compose
- **EF Core Migrations**: Schema versioning through Entity Framework migrations
- **Value Object Embedding**: Storing structured values inline for developer ergonomics

### API Design Patterns
- **Controller-based APIs**: Traditional ASP.NET Core controller pattern
- **DTO Mapping**: Clear separation between domain entities and API contracts
- **Swagger Documentation**: Runtime OpenAPI generation for interactive docs

### Testing Approach
- **Shared Database Fixture**: PostgreSQL integration testing
- **Domain Entity Coverage**: Comprehensive unit tests for business logic
- **Controller Testing**: API endpoint validation

## Next Steps Priority

### High Priority
1. **Complete Entity Model**: Implement missing entities from comprehensive specification
   - Organization, UserOrganization (multi-tenancy)
   - Contact, Conversation, Message (communication)
   - Attachment, AttachmentLink (file management)
   - ApplicationQuestion, ApplicationStatusEvent, EventLog (audit trail)

2. **Multi-Tenant Support**: Implement organization-scoped data access patterns
   - OrganizationId on all scoped entities
   - Authorization middleware for membership validation
   - Data filtering by organization context

3. **Audit & Provenance**: Add comprehensive tracking capabilities
   - GeneratedBy fields on content entities
   - Status transition events
   - Generic event logging system

### Medium Priority
1. **Enhanced API Controllers**: Update controllers for complete entity model
2. **Frontend Integration**: Update React client for full data model
3. **Migration Scripts**: Create migrations for expanded entity model
4. **Testing Coverage**: Expand tests for new entities and relationships

### Low Priority
1. **Advanced Features**: Search, analytics, workflow automation
2. **External Integrations**: JobUp ingestor, object storage
3. **Performance Optimization**: Indexing, caching, scaling patterns

## Important Patterns and Preferences

### Code Organization
- **Domain-Driven Design**: Clear separation of business logic from infrastructure
- **Clean Architecture**: Dependency inversion and layered approach
- **Explicit Configuration**: Entity Framework configurations in separate files

### Development Workflow
- **Migration-First**: Always create migrations for entity changes
- **Test Coverage**: Write tests for all domain logic
- **Documentation-Driven**: Keep Swagger docs current with implementation

### Data Modeling
- **Soft Deletion**: Use ArchivedAt for all mutable entities
- **Immutable Events**: Status transitions and audit events append-only
- **Value Objects**: Embed structured data for convenience

## Learnings and Project Insights

### Technical Insights
- **PostgreSQL Integration**: Smooth setup with Docker Compose for development
- **EF Core Patterns**: Value object embedding works well for developer experience
- **Testing Strategy**: Shared database fixture provides reliable integration testing

### Architectural Insights
- **Multi-Tenancy Complexity**: Organization-scoped entities require careful access control
- **AI Integration**: Provenance tracking needs to be built into content entities from start
- **Event Sourcing**: Application aggregate well-suited for event-driven patterns

### Development Insights
- **Migration Workflow**: Critical to create migrations immediately after entity changes
- **Documentation Value**: Interactive Swagger docs accelerate development and testing
- **Client Separation**: API-first design enables independent frontend development

## Immediate Action Items

1. **Entity Model Gap Analysis**: Compare current implementation against README specification
2. **Migration Planning**: Identify all missing entities and relationships
3. **Multi-Tenant Design**: Plan organization-scoped access patterns
4. **Testing Strategy**: Expand test coverage for new entities
5. **Client Synchronization**: Update React frontend for expanded API surface
