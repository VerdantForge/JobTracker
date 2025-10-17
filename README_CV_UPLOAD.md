# CV Upload Functionality

This document describes the CV/Resume upload functionality implemented in JobTracker, including the infrastructure, API endpoints, and usage examples.

## Architecture Overview

The CV upload system consists of:
1. **MinIO S3 Storage**: S3-compatible object storage for file persistence
2. **Resume Entity**: Database metadata tracking uploaded files
3. **Storage Service**: Abstraction layer for S3 operations
4. **REST API**: Endpoints for upload, list, download, and manage resumes

## Infrastructure

### MinIO Setup

MinIO runs as a Docker service providing S3-compatible object storage:

- **S3 API Port**: 9000
- **Web Console**: 9001
- **Bucket**: `resumes`
- **Credentials**: 
  - Access Key: `minioadmin`
  - Secret Key: `minioadmin123`

The `minio-init` service automatically creates the `resumes` bucket on startup.

### Storage Structure

Files are stored with the following path pattern:
```
{organization_id}/{user_id}/resumes/{uuid}.pdf
```

Example:
```
550e8400-e29b-41d4-a716-446655440000/123e4567-e89b-12d3-a456-426614174000/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7.pdf
```

## Database Schema

The `Resumes` table stores metadata about uploaded CVs:

| Column | Type | Description |
|--------|------|-------------|
| Id | Guid | Primary key |
| UserId | Guid | Owner of the resume (FK to Users) |
| OrganizationId | Guid | Organization context (FK to Organizations) |
| FileName | string | Original filename |
| StoragePath | string | S3 object key (unique) |
| ContentType | string | MIME type (application/pdf) |
| FileSizeBytes | long | File size |
| Hash | string | SHA256 hash for integrity |
| IsDefault | bool | Whether this is the user's default resume |
| CreatedAt | DateTimeOffset | Creation timestamp |
| UpdatedAt | DateTimeOffset | Last update timestamp |
| ArchivedAt | DateTimeOffset? | Soft deletion timestamp |

## API Endpoints

### 1. Upload Resume

**POST** `/api/resumes/upload`

Upload a new resume file for a user.

**Request:**
- Content-Type: `multipart/form-data`
- Form Fields:
  - `userId` (Guid, required): User ID
  - `organizationId` (Guid, required): Organization ID
  - `setAsDefault` (bool, optional): Set as default resume
  - `file` (IFormFile, required): PDF file

**Constraints:**
- File type: PDF only (`application/pdf`)
- Max size: 10MB

**Response:** `201 Created`
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "userId": "123e4567-e89b-12d3-a456-426614174000",
  "organizationId": "550e8400-e29b-41d4-a716-446655440000",
  "fileName": "John_Doe_Resume.pdf",
  "contentType": "application/pdf",
  "fileSizeBytes": 245678,
  "isDefault": true,
  "createdAt": "2025-01-17T10:00:00Z",
  "updatedAt": "2025-01-17T10:00:00Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/resumes/upload \
  -F "userId=123e4567-e89b-12d3-a456-426614174000" \
  -F "organizationId=550e8400-e29b-41d4-a716-446655440000" \
  -F "setAsDefault=true" \
  -F "file=@/path/to/resume.pdf"
```

### 2. List User Resumes

**GET** `/api/resumes/user/{userId}?organizationId={organizationId}`

Get all resumes for a specific user in an organization.

**Parameters:**
- `userId` (path, required): User ID
- `organizationId` (query, required): Organization ID

**Response:** `200 OK`
```json
[
  {
    "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "userId": "123e4567-e89b-12d3-a456-426614174000",
    "organizationId": "550e8400-e29b-41d4-a716-446655440000",
    "fileName": "John_Doe_Resume.pdf",
    "contentType": "application/pdf",
    "fileSizeBytes": 245678,
    "isDefault": true,
    "createdAt": "2025-01-17T10:00:00Z",
    "updatedAt": "2025-01-17T10:00:00Z"
  }
]
```

Resumes are returned ordered by:
1. Default status (default resumes first)
2. Creation date (newest first)

**cURL Example:**
```bash
curl http://localhost:5000/api/resumes/user/123e4567-e89b-12d3-a456-426614174000?organizationId=550e8400-e29b-41d4-a716-446655440000
```

### 3. Get Resume Details

**GET** `/api/resumes/{id}`

Get metadata for a specific resume.

**Parameters:**
- `id` (path, required): Resume ID

**Response:** `200 OK`
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "userId": "123e4567-e89b-12d3-a456-426614174000",
  "organizationId": "550e8400-e29b-41d4-a716-446655440000",
  "fileName": "John_Doe_Resume.pdf",
  "contentType": "application/pdf",
  "fileSizeBytes": 245678,
  "isDefault": true,
  "createdAt": "2025-01-17T10:00:00Z",
  "updatedAt": "2025-01-17T10:00:00Z"
}
```

**cURL Example:**
```bash
curl http://localhost:5000/api/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7
```

### 4. Download Resume

**GET** `/api/resumes/{id}/download`

Download the actual resume file.

**Parameters:**
- `id` (path, required): Resume ID

**Response:** `200 OK`
- Content-Type: `application/pdf`
- Content-Disposition: `attachment; filename="John_Doe_Resume.pdf"`
- Body: Binary PDF data

**cURL Example:**
```bash
curl -O -J http://localhost:5000/api/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7/download
```

**Browser:**
```
http://localhost:5000/api/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7/download
```

### 5. Set Default Resume

**PATCH** `/api/resumes/{id}/set-default`

Set a resume as the user's default resume. Automatically unsets any other default resumes for the user.

**Parameters:**
- `id` (path, required): Resume ID

**Response:** `200 OK`
```json
{
  "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "userId": "123e4567-e89b-12d3-a456-426614174000",
  "organizationId": "550e8400-e29b-41d4-a716-446655440000",
  "fileName": "John_Doe_Resume.pdf",
  "contentType": "application/pdf",
  "fileSizeBytes": 245678,
  "isDefault": true,
  "createdAt": "2025-01-17T10:00:00Z",
  "updatedAt": "2025-01-17T10:15:00Z"
}
```

**cURL Example:**
```bash
curl -X PATCH http://localhost:5000/api/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7/set-default
```

### 6. Delete Resume

**DELETE** `/api/resumes/{id}`

Delete a resume (soft delete in database + delete from S3).

**Parameters:**
- `id` (path, required): Resume ID

**Response:** `204 No Content`

**cURL Example:**
```bash
curl -X DELETE http://localhost:5000/api/resumes/7c9e6679-7425-40de-944b-e07fc1f90ae7
```

## Configuration

### Application Settings

S3 configuration in `appsettings.json`:

```json
{
  "S3": {
    "ServiceUrl": "http://localhost:9000",
    "AccessKey": "minioadmin",
    "SecretKey": "minioadmin123",
    "BucketName": "resumes",
    "ForcePathStyle": true
  }
}
```

For Docker deployment, update `ServiceUrl` to use the MinIO service name:
```json
{
  "S3": {
    "ServiceUrl": "http://minio:9000"
  }
}
```

### Docker Compose

Start all services including MinIO:

```bash
docker-compose up -d
```

Access MinIO Console:
```
http://localhost:9001
Username: minioadmin
Password: minioadmin123
```

## Security Considerations

### Current Implementation
- File type validation (PDF only)
- File size limit (10MB)
- SHA256 hash for integrity verification
- Multi-tenant isolation via OrganizationId
- Soft deletion pattern

### Future Enhancements
- Authentication/Authorization middleware
- Virus scanning integration
- Encryption at rest
- Access logging and audit trail
- Rate limiting on uploads
- User quota management

## Multi-Tenant Architecture

Each resume is scoped to:
1. **User**: The resume owner
2. **Organization**: The organizational context

This allows:
- Users to maintain separate resumes for different organizations
- Organizations to isolate their data
- Proper access control at the organization level

## Error Handling

The API returns appropriate HTTP status codes:

- `200 OK`: Successful operation
- `201 Created`: Resume successfully uploaded
- `204 No Content`: Resume successfully deleted
- `400 Bad Request`: Invalid input (wrong file type, size, etc.)
- `404 Not Found`: Resume not found
- `500 Internal Server Error`: Server-side error (logged)

All errors are logged with structured logging for debugging.

## Testing the API

### Using Swagger UI

1. Start the application
2. Navigate to `http://localhost:5000/swagger`
3. Find the `Resumes` section
4. Use "Try it out" to test endpoints interactively

### Using Postman

Import the following collection:

```json
{
  "info": {
    "name": "JobTracker Resume API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Upload Resume",
      "request": {
        "method": "POST",
        "url": "http://localhost:5000/api/resumes/upload",
        "body": {
          "mode": "formdata",
          "formdata": [
            {"key": "userId", "value": "123e4567-e89b-12d3-a456-426614174000"},
            {"key": "organizationId", "value": "550e8400-e29b-41d4-a716-446655440000"},
            {"key": "setAsDefault", "value": "true"},
            {"key": "file", "type": "file", "src": "/path/to/resume.pdf"}
          ]
        }
      }
    }
  ]
}
```

## Development Workflow

1. **Start services**: `docker-compose up -d`
2. **Run migrations**: Automatic on startup in Development mode
3. **Test upload**: Use Swagger UI or cURL
4. **Verify storage**: Check MinIO Console at http://localhost:9001
5. **Check database**: Use pgweb at http://localhost:8081

## Troubleshooting

### MinIO Connection Issues

Check MinIO is running:
```bash
docker ps | grep minio
```

Check MinIO logs:
```bash
docker logs jobtracker-minio
```

Test MinIO connectivity:
```bash
curl http://localhost:9000/minio/health/live
```

### Upload Failures

1. Check file size is under 10MB
2. Verify file is a PDF
3. Check MinIO is accessible
4. Review application logs for details

### Database Issues

Check migration status:
```bash
dotnet ef migrations list --project JobTracker
```

Apply migrations manually:
```bash
dotnet ef database update --project JobTracker
```

## Future Enhancements

1. **File Format Support**: Add support for DOCX, RTF, etc.
2. **Preview Generation**: Generate thumbnails or preview images
3. **Version Control**: Track resume versions over time
4. **Batch Operations**: Upload/delete multiple resumes
5. **Search**: Full-text search within resume content
6. **Analytics**: Track resume usage and effectiveness
7. **Templates**: Provide resume templates
8. **AI Integration**: Auto-fill resume data, optimize content

## Related Documentation

- [Docker Setup](README_DOCKER.md)
- [PostgreSQL Setup](README_POSTGRES.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Main README](README.md)
