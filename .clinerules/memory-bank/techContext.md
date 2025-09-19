# Tech Context

## Technology Stack

### Core Framework
- **.NET 8.0**: Modern C# runtime with latest language features
- **ASP.NET Core Web API**: RESTful API framework with built-in OpenAPI support
- **Entity Framework Core**: ORM with PostgreSQL provider for production
- **PostgreSQL**: Production database with advanced features for multi-tenant data

### Development Tools
- **Visual Studio Code**: Primary IDE with C# DevKit extension
- **Swashbuckle**: OpenAPI/Swagger documentation generation
- **xUnit**: Unit testing framework with comprehensive assertions
- **dotnet CLI**: Build, test, and project management tooling

### API Documentation
- **OpenAPI 3.0**: Auto-generated specification at runtime
- **Swagger UI**: Interactive documentation at `/swagger` endpoint
- **Try-it-out functionality**: Direct API testing from documentation
- **Real-time schema generation**: Documentation stays in sync with code

## Development Environment

### Prerequisites
- .NET 8.0 SDK installed
- PostgreSQL for production (Docker Compose provided)
- Visual Studio Code with C# DevKit extension

### Project Structure
```
JobTracker/
├── Controllers/           # API endpoints
├── Domain/
│   ├── Entities/         # Core business objects
│   └── ValueObjects/     # Embedded value types
├── DTOs/                 # Data transfer objects
├── Mappings/             # Entity to DTO conversion
├── Middleware/           # Cross-cutting concerns
├── Migrations/           # EF Core database migrations
├── Persistence/          # Data access layer
│   └── Configurations/   # Entity configurations
└── Properties/           # Launch settings
```

### Database Setup
- **PostgreSQL**: Production database via Docker Compose
- **Entity Framework Migrations**: Schema versioning and deployment
- **Connection Strings**: Environment-specific configuration
- **Development Tools**: Built-in migration commands

### Debugging Configuration
Multiple launch configurations available:
- **Launch JobTracker API**: Full debugging with browser launch
- **Launch JobTracker API (No Browser)**: API-only debugging
- **Attach to JobTracker**: Attach to running process
- **Debug Tests**: Unit test debugging support

Key debugging features:
- Full breakpoint support with IntelliSense
- Inline variable inspection
- Debug console with auto-completion
- Automatic build before debugging
- Environment variable configuration

## Development Workflows

### Dependency Management
- **dotnet-outdated**: Global tool for package updates
- **Security Updates**: Regular dependency scanning
- **Automated Updates**: `dotnet outdated -u` command
- **Version Tracking**: Careful monitoring of breaking changes

### Database Migrations
Essential workflow for schema changes:
```bash
# Create migration after entity changes
dotnet ef migrations add <MigrationName> --project JobTracker

# Apply pending migrations
dotnet ef database update --project JobTracker

# Review generated migration code before applying
dotnet ef migrations script --project JobTracker
```

### Testing Strategy
- **Unit Tests**: Comprehensive domain entity coverage
- **Controller Tests**: API endpoint validation
- **Integration Tests**: Database interaction testing
- **Test Database**: Shared PostgreSQL fixture for consistent testing

### Build and Deployment
- **Development Tasks**: VS Code integrated build/test/watch tasks
- **Command Palette Integration**: Easy access to common operations
- **Hot Reload**: File watching for rapid development
- **Clean Builds**: Artifact management and cleanup

## Integration Points

### Client Applications
- **React Frontend**: TypeScript-based UI in JobTracker.Client/
- **Orval Code Generation**: Planned automatic client generation
- **API-First Design**: Clean separation between frontend and backend

### External Systems
- **JobUp Ingestor**: Planned integration for job posting ingestion
- **Object Storage**: Future attachment storage via URI references
- **External APIs**: Extensible design for third-party integrations

## Technical Constraints

### Performance Considerations
- **High Write Volume**: Message and EventLog tables expected to scale
- **Indexing Strategy**: Optimized for organization-scoped queries
- **Storage Patterns**: Out-of-band attachment storage
- **Event Sourcing Ready**: Application aggregate designed for event streams

### Security & Compliance
- **Multi-Tenant Isolation**: Organization-scoped data protection
- **Authorization Patterns**: Membership-based access control
- **Future PII Handling**: Encryption at rest for sensitive data
- **Audit Trails**: Comprehensive logging for compliance

### Scalability Patterns
- **Append-Only Events**: Immutable status transitions
- **Soft Deletion**: Data retention with archival
- **Connection Pooling**: EF Core connection management
- **Horizontal Scaling**: Stateless API design

## Development Best Practices

### Code Organization
- **Domain-Driven Design**: Clear business logic separation
- **Clean Architecture**: Dependency inversion and layering
- **Value Objects**: Immutable business concepts
- **Entity Configurations**: Explicit database mapping

### Testing Philosophy
- **Test-First Development**: Write tests before implementation
- **Integration Testing**: Real database interactions
- **Mocking Strategies**: External dependency isolation
- **Coverage Goals**: Comprehensive domain coverage

### Documentation Standards
- **Self-Documenting Code**: Clear naming and structure
- **OpenAPI Annotations**: Rich API documentation
- **README Maintenance**: Up-to-date setup instructions
- **Architectural Decision Records**: Document key choices

## Future Technical Roadmap

### Planned Integrations
- **Client Code Generation**: Orval-based TypeScript client
- **Search Services**: ElasticSearch or similar for full-text search
- **Message Queues**: Asynchronous processing for heavy workloads
- **Caching Layer**: Redis for performance optimization

### Infrastructure Evolution
- **Container Orchestration**: Kubernetes deployment readiness
- **Monitoring & Observability**: Structured logging and metrics
- **API Gateway**: Rate limiting and request routing
- **Database Scaling**: Read replicas and connection pooling

### Development Tooling
- **CI/CD Pipelines**: Automated testing and deployment
- **Code Quality Tools**: Static analysis and formatting
- **Performance Profiling**: Bottleneck identification and optimization
- **Security Scanning**: Vulnerability detection and remediation
