namespace JobTracker.Services;

/// <summary>
/// Interface for cloud storage operations (S3-compatible).
/// </summary>
public interface IStorageService
{
    /// <summary>
    /// Uploads a file to storage.
    /// </summary>
    /// <param name="stream">The file content stream</param>
    /// <param name="key">The storage key/path for the file</param>
    /// <param name="contentType">The MIME content type</param>
    /// <param name="cancellationToken">Cancellation token</param>
    /// <returns>The storage key where the file was saved</returns>
    Task<string> UploadFileAsync(Stream stream, string key, string contentType, CancellationToken cancellationToken = default);

    /// <summary>
    /// Downloads a file from storage.
    /// </summary>
    /// <param name="key">The storage key/path of the file</param>
    /// <param name="cancellationToken">Cancellation token</param>
    /// <returns>A tuple containing the file stream and content type</returns>
    Task<(Stream Stream, string ContentType)> DownloadFileAsync(string key, CancellationToken cancellationToken = default);

    /// <summary>
    /// Deletes a file from storage.
    /// </summary>
    /// <param name="key">The storage key/path of the file</param>
    /// <param name="cancellationToken">Cancellation token</param>
    Task DeleteFileAsync(string key, CancellationToken cancellationToken = default);

    /// <summary>
    /// Checks if a file exists in storage.
    /// </summary>
    /// <param name="key">The storage key/path of the file</param>
    /// <param name="cancellationToken">Cancellation token</param>
    /// <returns>True if the file exists, false otherwise</returns>
    Task<bool> FileExistsAsync(string key, CancellationToken cancellationToken = default);
}
