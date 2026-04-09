using Xunit;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.ValueObjects;

public class ExternalIdTests
{
    [Fact]
    public void Create_Valid_ReturnsInstance()
    {
        var id = ExternalId.Create("linkedin", "12345 ");
        Assert.Equal("linkedin", id.System);
        Assert.Equal("12345", id.Value);
        Assert.Equal("linkedin:12345", id.ToString());
    }

    [Theory]
    [InlineData("", "v")]
    [InlineData(" ", "v")]
    [InlineData("sys", "")] 
    [InlineData("sys", " ")] 
    public void Create_Invalid_Throws(string system, string value)
    {
        Assert.Throws<ArgumentException>(() => ExternalId.Create(system, value));
    }

    [Fact]
    public void Create_NullArguments_Throws()
    {
        Assert.Throws<ArgumentException>(() => ExternalId.Create(null!, "val"));
        Assert.Throws<ArgumentException>(() => ExternalId.Create("sys", null!));
    }

    [Fact]
    public void Equality_BasedOnSystemAndValue()
    {
        var a = ExternalId.Create("gh", "abc");
        var b = ExternalId.Create("gh", "abc");
        Assert.Equal(a, b);
        Assert.Equal(a.GetHashCode(), b.GetHashCode());
    }
}
