using System.Text.Json;
using System.Text.Json.Serialization;

namespace JobTracker.Services;

/// <summary>
/// Service for verifying Clerk M2M tokens via HTTP API
/// </summary>
public class ClerkM2MTokenService : IClerkM2MTokenService
{
    private readonly HttpClient _httpClient;
    private readonly IConfiguration _configuration;
    private readonly ILogger<ClerkM2MTokenService> _logger;

    public ClerkM2MTokenService(
        HttpClient httpClient,
        IConfiguration configuration,
        ILogger<ClerkM2MTokenService> logger)
    {
        _httpClient = httpClient;
        _configuration = configuration;
        _logger = logger;
    }

    public async Task<bool> VerifyTokenAsync(string token)
    {
        var result = await VerifyTokenWithDetailsAsync(token);
        return result != null && !result.Expired && !result.Revoked;
    }

    public async Task<M2MTokenVerificationResult?> VerifyTokenWithDetailsAsync(string token)
    {
        try
        {
            var verifyUrl = _configuration["Clerk:M2M:VerifyUrl"];
            if (string.IsNullOrEmpty(verifyUrl))
            {
                _logger.LogError("Clerk M2M verify URL not configured");
                return null;
            }

            // Get the API's own machine secret key for authentication
            var apiMachineSecretKey = _configuration["Clerk:M2M:MachineSecretKey"];
            if (string.IsNullOrEmpty(apiMachineSecretKey))
            {
                _logger.LogError("Clerk M2M machine secret key not configured");
                return null;
            }

            _logger.LogDebug("Verifying M2M token with Clerk API");

            var request = new HttpRequestMessage(HttpMethod.Post, verifyUrl);
            request.Headers.Add("Authorization", $"Bearer {apiMachineSecretKey}");
            request.Content = JsonContent.Create(new { token });

            var response = await _httpClient.SendAsync(request);

            if (!response.IsSuccessStatusCode)
            {
                var errorContent = await response.Content.ReadAsStringAsync();
                _logger.LogWarning(
                    "M2M token verification failed. Status: {StatusCode}, Error: {Error}",
                    response.StatusCode,
                    errorContent);
                return null;
            }

            var responseContent = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<ClerkM2MTokenResponse>(responseContent);

            if (result == null)
            {
                _logger.LogError("Failed to deserialize Clerk M2M token response");
                return null;
            }

            _logger.LogInformation(
                "M2M token verified successfully. Subject: {Subject}, Expired: {Expired}, Revoked: {Revoked}",
                result.Subject,
                result.Expired,
                result.Revoked);

            return new M2MTokenVerificationResult
            {
                Id = result.Id,
                Subject = result.Subject,
                Scopes = result.Scopes,
                Revoked = result.Revoked,
                Expired = result.Expired,
                Expiration = result.Expiration
            };
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Exception occurred while verifying M2M token");
            return null;
        }
    }

    /// <summary>
    /// Response from Clerk M2M token verification API
    /// </summary>
    private class ClerkM2MTokenResponse
    {
        [JsonPropertyName("id")]
        public string Id { get; set; } = string.Empty;

        [JsonPropertyName("subject")]
        public string Subject { get; set; } = string.Empty;

        [JsonPropertyName("scopes")]
        public List<string> Scopes { get; set; } = new();

        [JsonPropertyName("claims")]
        public object? Claims { get; set; }

        [JsonPropertyName("revoked")]
        public bool Revoked { get; set; }

        [JsonPropertyName("revocationReason")]
        public string? RevocationReason { get; set; }

        [JsonPropertyName("expired")]
        public bool Expired { get; set; }

        [JsonPropertyName("expiration")]
        public long? Expiration { get; set; }

        [JsonPropertyName("createdAt")]
        public long CreatedAt { get; set; }

        [JsonPropertyName("updatedAt")]
        public long UpdatedAt { get; set; }
    }
}
