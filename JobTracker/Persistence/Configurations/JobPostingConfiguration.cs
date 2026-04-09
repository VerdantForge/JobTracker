using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class JobPostingConfiguration : IEntityTypeConfiguration<JobPosting>
{
    public void Configure(EntityTypeBuilder<JobPosting> builder)
    {
        builder.ToTable("JobPostings");
        builder.HasKey(j => j.Id);
        builder.Property(j => j.Title).IsRequired().HasMaxLength(300);
        builder.Property(j => j.Description).HasMaxLength(8000);
        builder.Property(j => j.DescriptionLanguageCode).HasMaxLength(5);
        builder.Property(j => j.ApplicationLink).HasMaxLength(1000);
        builder.Property(j => j.Location).HasMaxLength(500);
        builder.Property(j => j.WorkloadFte).HasPrecision(4, 3);

        builder.HasOne(j => j.Company)
            .WithMany(c => c.JobPostings)
            .HasForeignKey(j => j.CompanyId);

        // Organization foreign key constraint (nullable - null means public/global posting)
        builder.HasOne<Organization>()
            .WithMany()
            .HasForeignKey(j => j.OrganizationId)
            .OnDelete(DeleteBehavior.Restrict)
            .IsRequired(false);

        builder.OwnsMany<ExternalId>("_externalIds", b =>
        {
            b.ToTable("JobPostingExternalIds");
            b.WithOwner().HasForeignKey("JobPostingId");
            b.HasKey("JobPostingId", "System", "Value");
            b.Property(e => e.System).HasMaxLength(100).IsRequired();
            b.Property(e => e.Value).HasMaxLength(200).IsRequired();
        });
        builder.Navigation("_externalIds").UsePropertyAccessMode(PropertyAccessMode.Field);

        builder.OwnsMany<LanguageRequirement>("_spokenLanguageRequirements", b =>
        {
            b.ToTable("JobPostingLanguageRequirements");
            b.WithOwner().HasForeignKey("JobPostingId");
            b.HasKey("JobPostingId", "LanguageCode");
            b.Property(l => l.LanguageCode).HasMaxLength(5).IsRequired();
            b.Property(l => l.Level).IsRequired();
        });
        builder.Navigation("_spokenLanguageRequirements").UsePropertyAccessMode(PropertyAccessMode.Field);

        // Ignore the public collections since we're using the private fields
        builder.Ignore(j => j.ExternalIds);
        builder.Ignore(j => j.SpokenLanguageRequirements);

        builder.OwnsOne(j => j.SalaryRange, sr =>
        {
            sr.Property(p => p.Min).HasPrecision(18, 2);
            sr.Property(p => p.Max).HasPrecision(18, 2);
            sr.Property(p => p.Currency).HasMaxLength(3);
            sr.Property(p => p.Period).HasConversion<string>().HasMaxLength(20);
        });
    }
}
