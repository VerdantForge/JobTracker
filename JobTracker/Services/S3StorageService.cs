using Amazon.S3;
using Amazon.S3.Model;

namespace JobTracker.Services;

/// <summary>
/// S3-compatible storage service implementation using AWS SDK.
/// Works with MinIO and AWS S3.
/// </summary>
public class S3StorageService : IStorageService
{
    private readonly IAmazonS3 _s3Client;
    private readonly string _bucketName;
    private readonly ILogger<S3StorageService> _logger;

    public S3StorageService(IAmazonS3 s3Client, IConfiguration configuration, ILogger<S3StorageService> logger)
    {
        _s3Client = s3Client;
        _bucketName = configuration["S3:BucketName"] ?? "resumes";
        _logger = logger;
    }

    public async Task<string> UploadFileAsync(Stream stream, string key, string contentType, CancellationToken cancellationToken = default)
    {
        try
        {
            var putRequest = new PutObjectRequest
            {
                BucketName = _bucketName,
                Key = key,
                InputStream = stream,
                ContentType = contentType,
                AutoCloseStream = false
            };

            var response = await _s3Client.PutObjectAsync(putRequest, cancellationToken);

            if (response.HttpStatusCode != System.Net.HttpStatusCode.OK)
            {
                throw new Exception($"Failed to upload file to S3. Status code: {response.HttpStatusCode}");
            }

            _logger.LogInformation("Successfully uploaded file to S3: {Key}", key);
            return key;
        }
        catch (AmazonS3Exception ex)
        {
            _logger.LogError(ex, "S3 error uploading file {Key}: {Message}", key, ex.Message);
            throw new Exception($"Failed to upload file to storage: {ex.Message}", ex);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error uploading file {Key}: {Message}", key, ex.Message);
            throw;
        }
    }

    public async Task<(Stream Stream, string ContentType)> DownloadFileAsync(string key, CancellationToken cancellationToken = default)
    {
        try
        {
            var getRequest = new GetObjectRequest
            {
                BucketName = _bucketName,
                Key = key
            };

            var response = await _s3Client.GetObjectAsync(getRequest, cancellationToken);

            if (response.HttpStatusCode != System.Net.HttpStatusCode.OK)
            {
                throw new Exception($"Failed to download file from S3. Status code: {response.HttpStatusCode}");
            }

            _logger.LogInformation("Successfully downloaded file from S3: {Key}", key);
            return (response.ResponseStream, response.Headers.ContentType);
        }
        catch (AmazonS3Exception ex)
        {
            _logger.LogError(ex, "S3 error downloading file {Key}: {Message}", key, ex.Message);
            throw new Exception($"Failed to download file from storage: {ex.Message}", ex);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error downloading file {Key}: {Message}", key, ex.Message);
            throw;
        }
    }

    public async Task DeleteFileAsync(string key, CancellationToken cancellationToken = default)
    {
        try
        {
            var deleteRequest = new DeleteObjectRequest
            {
                BucketName = _bucketName,
                Key = key
            };

            var response = await _s3Client.DeleteObjectAsync(deleteRequest, cancellationToken);

            if (response.HttpStatusCode != System.Net.HttpStatusCode.NoContent
                && response.HttpStatusCode != System.Net.HttpStatusCode.OK)
            {
                throw new Exception($"Failed to delete file from S3. Status code: {response.HttpStatusCode}");
            }

            _logger.LogInformation("Successfully deleted file from S3: {Key}", key);
        }
        catch (AmazonS3Exception ex)
        {
            _logger.LogError(ex, "S3 error deleting file {Key}: {Message}", key, ex.Message);
            throw new Exception($"Failed to delete file from storage: {ex.Message}", ex);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error deleting file {Key}: {Message}", key, ex.Message);
            throw;
        }
    }

    public async Task<bool> FileExistsAsync(string key, CancellationToken cancellationToken = default)
    {
        try
        {
            var request = new GetObjectMetadataRequest
            {
                BucketName = _bucketName,
                Key = key
            };

            await _s3Client.GetObjectMetadataAsync(request, cancellationToken);
            return true;
        }
        catch (AmazonS3Exception ex) when (ex.StatusCode == System.Net.HttpStatusCode.NotFound)
        {
            return false;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error checking file existence {Key}: {Message}", key, ex.Message);
            throw;
        }
    }
}
