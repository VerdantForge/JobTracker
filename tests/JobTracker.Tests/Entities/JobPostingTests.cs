using Xunit;
using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.Entities;

public class JobPostingTests
{
    [Fact]
    public void AddExternalId_Idempotent()
    {
        var jp = new JobPosting { Title = "Dev", CompanyId = Guid.NewGuid() };
        var ext = ExternalId.Create("li", "abc");
        jp.AddExternalId(ext);
        var updated1 = jp.UpdatedAt;
        jp.AddExternalId(ext);
        Assert.Single(jp.ExternalIds);
        Assert.Equal(updated1, jp.UpdatedAt); // unchanged after duplicate
    }

    [Fact]
    public void SetSalaryRange_TouchesUpdatedAt()
    {
        var jp = new JobPosting { Title = "Dev", CompanyId = Guid.NewGuid() };
        var original = jp.UpdatedAt;
        Thread.Sleep(5); // ensure clock tick
        jp.SetSalaryRange(SalaryRange.Create(1, 2, "USD"));
        Assert.NotNull(jp.SalaryRange);
        Assert.True(jp.UpdatedAt > original);
    }

    [Fact]
    public void AddLanguageRequirement_UniquePerLanguage()
    {
        var jp = new JobPosting { Title = "Dev", CompanyId = Guid.NewGuid() };
        jp.AddLanguageRequirement(LanguageRequirement.Create("en", LanguageLevel.Professional));
        var updated1 = jp.UpdatedAt;
        jp.AddLanguageRequirement(LanguageRequirement.Create("en", LanguageLevel.Native));
        Assert.Single(jp.SpokenLanguageRequirements);
        Assert.Equal(updated1, jp.UpdatedAt); // no change on duplicate language
    }
}
