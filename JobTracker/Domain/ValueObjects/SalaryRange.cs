namespace JobTracker.Domain.ValueObjects;

public enum SalaryPeriod
{
    Annual
}

public sealed record SalaryRange
{
    public decimal Min { get; }
    public decimal Max { get; }
    public string Currency { get; }
    public SalaryPeriod Period { get; }

    private SalaryRange(decimal min, decimal max, string currency, SalaryPeriod period)
    {
        Min = min;
        Max = max;
        Currency = currency;
        Period = period;
    }

    public static SalaryRange Create(decimal min, decimal max, string currency, SalaryPeriod period = SalaryPeriod.Annual)
    {
        if (min < 0) throw new ArgumentOutOfRangeException(nameof(min));
        if (max < min) throw new ArgumentException("Max must be >= Min", nameof(max));
        if (string.IsNullOrWhiteSpace(currency) || currency.Length != 3) throw new ArgumentException("Currency must be ISO 4217 code", nameof(currency));
        return new SalaryRange(min, max, currency.ToUpperInvariant(), period);
    }
}