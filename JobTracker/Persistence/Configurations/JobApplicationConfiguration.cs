using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class JobApplicationConfiguration : IEntityTypeConfiguration<JobApplication>
{
    public void Configure(EntityTypeBuilder<JobApplication> builder)
    {
        builder.ToTable("JobApplications");

        builder.HasKey(ja => ja.Id);

        builder.Property(ja => ja.Id)
            .IsRequired();

        builder.Property(ja => ja.UserId)
            .IsRequired();

        builder.Property(ja => ja.JobPostingId)
            .IsRequired();

        builder.Property(ja => ja.Status)
            .IsRequired()
            .HasConversion<string>();

        builder.Property(ja => ja.AppliedAt)
            .IsRequired();

        builder.Property(ja => ja.StatusUpdatedAt);

        builder.Property(ja => ja.Notes)
            .HasMaxLength(2000);

        builder.Property(ja => ja.CoverLetter)
            .HasMaxLength(5000);

        builder.Property(ja => ja.Resume)
            .HasMaxLength(1000); // Assuming this stores file path or URL

        builder.Property(ja => ja.ApplicationSource)
            .HasMaxLength(200);

        builder.Property(ja => ja.ExpectedSalaryMin)
            .HasPrecision(18, 2);

        builder.Property(ja => ja.ExpectedSalaryMax)
            .HasPrecision(18, 2);

        builder.Property(ja => ja.SalaryCurrency)
            .HasMaxLength(3); // ISO currency codes

        builder.Property(ja => ja.LastFollowUpAt);

        builder.Property(ja => ja.NextFollowUpAt);

        builder.Property(ja => ja.InterviewDate);

        builder.Property(ja => ja.InterviewNotes)
            .HasMaxLength(2000);

        builder.Property(ja => ja.InterviewType)
            .HasMaxLength(100);

        builder.Property(ja => ja.CreatedAt)
            .IsRequired();

        builder.Property(ja => ja.UpdatedAt)
            .IsRequired();

        builder.Property(ja => ja.ArchivedAt);

        // Navigation properties
        builder.HasOne(ja => ja.User)
            .WithMany()
            .HasForeignKey(ja => ja.UserId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ja => ja.JobPosting)
            .WithMany()
            .HasForeignKey(ja => ja.JobPostingId)
            .OnDelete(DeleteBehavior.Restrict);

        // Indexes
        builder.HasIndex(ja => ja.UserId)
            .HasDatabaseName("IX_JobApplications_UserId");

        builder.HasIndex(ja => ja.JobPostingId)
            .HasDatabaseName("IX_JobApplications_JobPostingId");

        builder.HasIndex(ja => ja.Status)
            .HasDatabaseName("IX_JobApplications_Status");

        builder.HasIndex(ja => ja.AppliedAt)
            .HasDatabaseName("IX_JobApplications_AppliedAt");

        builder.HasIndex(ja => ja.ArchivedAt)
            .HasDatabaseName("IX_JobApplications_ArchivedAt");

        // Unique constraint to prevent duplicate applications
        builder.HasIndex(ja => new { ja.UserId, ja.JobPostingId })
            .IsUnique()
            .HasFilter("[ArchivedAt] IS NULL")
            .HasDatabaseName("IX_JobApplications_UserId_JobPostingId_Unique");
    }
}
