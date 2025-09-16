using Xunit;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.ValueObjects;

public class SalaryRangeTests
{
    [Fact]
    public void Create_Valid_SetsProperties()
    {
        var range = SalaryRange.Create(50000, 70000, "usd");
        Assert.Equal(50000, range.Min);
        Assert.Equal(70000, range.Max);
        Assert.Equal("USD", range.Currency);
        Assert.Equal(SalaryPeriod.Annual, range.Period);
    }

    [Theory]
    [InlineData(-1, 0, "USD")]
    [InlineData(10, 5, "USD")]
    [InlineData(0, 10, "")] 
    [InlineData(0, 10, "AB")] 
    [InlineData(0, 10, "USDD")] 
    public void Create_Invalid_Throws(decimal min, decimal max, string currency)
    {
        Assert.ThrowsAny<Exception>(() => SalaryRange.Create(min, max, currency));
    }

    [Fact]
    public void Create_NullCurrency_Throws()
    {
        Assert.Throws<ArgumentException>(() => SalaryRange.Create(0, 10, null!));
    }
}
