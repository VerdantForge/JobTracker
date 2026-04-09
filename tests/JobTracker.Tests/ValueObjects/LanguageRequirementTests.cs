using Xunit;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.ValueObjects;

public class LanguageRequirementTests
{
    [Fact]
    public void Create_NormalizesLanguageCode()
    {
        var req = LanguageRequirement.Create("EN", LanguageLevel.Professional);
        Assert.Equal("en", req.LanguageCode);
        Assert.Equal(LanguageLevel.Professional, req.Level);
    }

    [Theory]
    [InlineData("")]
    [InlineData("e")] 
    [InlineData("eng")] 
    [InlineData(" english ")] 
    public void Create_InvalidCode_Throws(string code)
    {
        Assert.Throws<ArgumentException>(() => LanguageRequirement.Create(code, LanguageLevel.Basic));
    }

    [Fact]
    public void Create_NullCode_Throws()
    {
        Assert.Throws<ArgumentException>(() => LanguageRequirement.Create(null!, LanguageLevel.Basic));
    }
}
