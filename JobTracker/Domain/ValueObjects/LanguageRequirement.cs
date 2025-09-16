namespace JobTracker.Domain.ValueObjects;

public enum LanguageLevel
{
    Basic,
    Conversational,
    Professional,
    Native
}

public sealed record LanguageRequirement
{
    public string LanguageCode { get; }
    public LanguageLevel Level { get; }

    private LanguageRequirement(string languageCode, LanguageLevel level)
    {
        LanguageCode = languageCode;
        Level = level;
    }

    public static LanguageRequirement Create(string languageCode, LanguageLevel level)
    {
        if (string.IsNullOrWhiteSpace(languageCode) || languageCode.Length != 2)
            throw new ArgumentException("Language code must be ISO 639-1 2 letters", nameof(languageCode));
        return new LanguageRequirement(languageCode.ToLowerInvariant(), level);
    }
}