# JobTracker Project Brief

## Project Overview
JobTracker is a .NET 9.0 Web API application designed to track job applications, companies, and user information. It serves as a backend API for managing job search activities.

## Core Requirements
- RESTful API for job tracking functionality
- Entity Framework Core with In-Memory database for development
- Clean architecture with Domain-Driven Design principles
- Comprehensive testing suite
- Proper debugging and development tooling

## Key Components
- **API Controllers**: Handle HTTP requests for Users, Companies, and Job Postings
- **Domain Entities**: Core business objects (User, Company, JobPosting, BaseEntity)
- **Value Objects**: Encapsulated business values (SalaryRange, LanguageRequirement, ExternalId)
- **DTOs**: Data transfer objects for API communication
- **Persistence Layer**: Entity Framework configuration and DbContext
- **Testing**: Unit tests for all domain components

## Technology Stack
- .NET 9.0
- ASP.NET Core Web API
- Entity Framework Core (In-Memory for development)
- xUnit for testing
- Visual Studio Code with C# DevKit

## Development Goals
- Maintainable and testable code structure
- Proper debugging and development experience
- Clear API documentation
- Comprehensive test coverage
- Following .NET best practices
