using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class InterviewContextConfiguration : IEntityTypeConfiguration<InterviewContext>
{
    public void Configure(EntityTypeBuilder<InterviewContext> builder)
    {
        builder.ToTable("InterviewContexts");
        builder.HasKey(ic => ic.Id);

        builder.Property(ic => ic.OrganizationId).IsRequired();
        builder.Property(ic => ic.InterviewType).IsRequired();
        builder.Property(ic => ic.Notes).HasMaxLength(2000);

        // Foreign key relationships
        builder.HasOne(ic => ic.JobPosting)
            .WithMany()
            .HasForeignKey(ic => ic.JobPostingId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ic => ic.Company)
            .WithMany()
            .HasForeignKey(ic => ic.CompanyId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ic => ic.JobApplication)
            .WithMany()
            .HasForeignKey(ic => ic.JobApplicationId)
            .OnDelete(DeleteBehavior.Restrict);

        // One-to-many relationship with InterviewQuestions
        builder.HasMany(ic => ic.Questions)
            .WithOne(iq => iq.InterviewContext)
            .HasForeignKey(iq => iq.InterviewContextId)
            .OnDelete(DeleteBehavior.Cascade);

        // Indexes for common queries
        builder.HasIndex(ic => ic.OrganizationId);
        builder.HasIndex(ic => ic.JobPostingId);
        builder.HasIndex(ic => ic.JobApplicationId);
        builder.HasIndex(ic => ic.InterviewType);
    }
}
