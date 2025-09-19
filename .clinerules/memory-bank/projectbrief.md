# JobTracker Project Brief

## Project Overview
JobTracker is a collaborative platform for job applications with an API-first design. Built as a .NET 8.0 Web API, it serves as a backend for managing comprehensive job search workflows with multi-tenant support and AI + human collaboration capabilities.

## Core Mission
- **API-First Design**: Easy integration into broader workflows and tooling
- **AI + Human Collaboration**: Playground for hybrid AI + Human job application workflows
- **Multi-Tenant Platform**: Support for organizations with proper data isolation
- **Extensibility**: Foundation for ingestion pipelines and workflow automation

## Key Architectural Principles
- **Multi-tenant collaboration**: Organization-scoped data with proper visibility controls
- **AI + human augmentation**: Built-in support for AI agents and human users
- **Clear provenance**: Track who (human/AI) created/modified what and when
- **Extensibility**: Designed for ingestion pipelines and workflow extensions

## Visibility & Tenancy Model
Two distinct visibility classes:
1. **Public (globally visible)**: Ingested Company records and public JobPosting records
2. **Organization-scoped**: User-created JobPostings, Applications, Conversations, Attachments, and internal enrichment artifacts (all carry OrganizationId)

Users may belong to multiple organizations via membership records. Authorization enforces users can only mutate entities within orgs they're members of.

## Core Technology Stack
- .NET 8.0
- ASP.NET Core Web API
- Entity Framework Core with PostgreSQL
- xUnit for testing
- Swashbuckle for OpenAPI/Swagger documentation
- Visual Studio Code with C# DevKit

## Development Goals
- Maintainable and testable code structure
- Comprehensive debugging and development experience
- Interactive API documentation via Swagger UI
- Full test coverage for domain components
- Following .NET best practices and DDD principles
- Support for database migrations and schema evolution
