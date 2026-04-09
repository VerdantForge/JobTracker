using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class CompanyConfiguration : IEntityTypeConfiguration<Company>
{
    public void Configure(EntityTypeBuilder<Company> builder)
    {
        builder.ToTable("Companies");
        builder.HasKey(c => c.Id);
        builder.Property(c => c.Name).IsRequired().HasMaxLength(300);
        builder.Property(c => c.Description).HasMaxLength(4000);
        builder.Property(c => c.Location).HasMaxLength(500);

        builder.OwnsMany<ExternalId>("_externalIds", b =>
        {
            b.ToTable("CompanyExternalIds");
            b.WithOwner().HasForeignKey("CompanyId");
            b.HasKey("CompanyId", "System", "Value");
            b.Property(e => e.System).HasMaxLength(100).IsRequired();
            b.Property(e => e.Value).HasMaxLength(200).IsRequired();
        });

        builder.Navigation("_externalIds").UsePropertyAccessMode(PropertyAccessMode.Field);

        // Ignore the public ExternalIds property since we're using the private _externalIds field
        builder.Ignore(c => c.ExternalIds);
    }
}
