using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;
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

        builder.Property(ja => ja.OrganizationId)
            .IsRequired();

        builder.Property(ja => ja.JobPostingId)
            .IsRequired();

        builder.Property(ja => ja.ApplicantUserId)
            .IsRequired();

        builder.Property(ja => ja.AssignedToUserId);

        builder.Property(ja => ja.Title)
            .HasMaxLength(500)
            .IsRequired();

        builder.Property(ja => ja.Status)
            .IsRequired()
            .HasConversion<string>();

        builder.Property(ja => ja.StatusChangedAt);

        builder.Property(ja => ja.SubmittedAt);

        builder.Property(ja => ja.Notes)
            .HasMaxLength(2000);

        builder.Property(ja => ja.CoverLetter)
            .HasMaxLength(5000);

        builder.Property(ja => ja.ResumeId);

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

        // External IDs configuration
        builder.OwnsMany(ja => ja.ExternalIds, externalId =>
        {
            externalId.Property(e => e.System)
                .HasMaxLength(100)
                .IsRequired();
            externalId.Property(e => e.Value)
                .HasMaxLength(500)
                .IsRequired();
            externalId.HasIndex(e => new { e.System, e.Value })
                .HasDatabaseName("IX_JobApplications_ExternalIds_System_Value");
        });

        // Navigation properties
        builder.HasOne(ja => ja.ApplicantUser)
            .WithMany()
            .HasForeignKey(ja => ja.ApplicantUserId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ja => ja.AssignedToUser)
            .WithMany()
            .HasForeignKey(ja => ja.AssignedToUserId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ja => ja.JobPosting)
            .WithMany()
            .HasForeignKey(ja => ja.JobPostingId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(ja => ja.Resume)
            .WithMany()
            .HasForeignKey(ja => ja.ResumeId)
            .OnDelete(DeleteBehavior.Restrict);

        // Organization foreign key constraint
        builder.HasOne<Organization>()
            .WithMany()
            .HasForeignKey(ja => ja.OrganizationId)
            .OnDelete(DeleteBehavior.Restrict);

        // Indexes
        builder.HasIndex(ja => ja.OrganizationId)
            .HasDatabaseName("IX_JobApplications_OrganizationId");

        builder.HasIndex(ja => ja.ApplicantUserId)
            .HasDatabaseName("IX_JobApplications_ApplicantUserId");

        builder.HasIndex(ja => ja.AssignedToUserId)
            .HasDatabaseName("IX_JobApplications_AssignedToUserId");

        builder.HasIndex(ja => ja.JobPostingId)
            .HasDatabaseName("IX_JobApplications_JobPostingId");

        builder.HasIndex(ja => ja.ResumeId)
            .HasDatabaseName("IX_JobApplications_ResumeId");

        builder.HasIndex(ja => ja.Status)
            .HasDatabaseName("IX_JobApplications_Status");

        builder.HasIndex(ja => ja.CreatedAt)
            .HasDatabaseName("IX_JobApplications_CreatedAt");

        builder.HasIndex(ja => ja.SubmittedAt)
            .HasDatabaseName("IX_JobApplications_SubmittedAt");

        builder.HasIndex(ja => ja.ArchivedAt)
            .HasDatabaseName("IX_JobApplications_ArchivedAt");

        // Unique constraint to prevent duplicate applications within organization
        builder.HasIndex(ja => new { ja.OrganizationId, ja.ApplicantUserId, ja.JobPostingId })
            .IsUnique()
            .HasFilter("\"ArchivedAt\" IS NULL")
            .HasDatabaseName("IX_JobApplications_OrganizationId_ApplicantUserId_JobPostingId_Unique");
    }
}
