namespace JobTracker.Domain.ValueObjects;

public sealed record ExternalId
{
    public string System { get; }
    public string Value { get; }

    private ExternalId(string system, string value)
    {
        System = system;
        Value = value;
    }

    public static ExternalId Create(string system, string value)
    {
        if (string.IsNullOrWhiteSpace(system)) throw new ArgumentException("System cannot be empty", nameof(system));
        if (string.IsNullOrWhiteSpace(value)) throw new ArgumentException("Value cannot be empty", nameof(value));
        return new ExternalId(system.Trim(), value.Trim());
    }

    public override string ToString() => $"{System}:{Value}";
}