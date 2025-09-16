using Xunit;
using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.Entities;

public class CompanyTests
{
    [Fact]
    public void AddExternalId_First_Adds()
    {
        var company = new Company { Name = "Test" };
        var ext = ExternalId.Create("gh", "123");
        company.AddExternalId(ext);
        Assert.Single(company.ExternalIds);
    }

    [Fact]
    public void AddExternalId_Duplicate_Idempotent()
    {
        var company = new Company { Name = "Test" };
        var ext1 = ExternalId.Create("gh", "123");
        var ext2 = ExternalId.Create("gh", "123");
        company.AddExternalId(ext1);
        var updatedAt1 = company.UpdatedAt;
        company.AddExternalId(ext2);
        Assert.Single(company.ExternalIds);
        Assert.Equal(updatedAt1, company.UpdatedAt); // no touch on duplicate
    }
}
