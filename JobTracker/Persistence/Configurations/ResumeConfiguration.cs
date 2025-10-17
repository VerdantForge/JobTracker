using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class ResumeConfiguration : IEntityTypeConfiguration<Resume>
{
    public void Configure(EntityTypeBuilder<Resume> builder)
    {
        builder.ToTable("Resumes");

        builder.HasKey(r => r.Id);

        builder.Property(r => r.UserId)
            .IsRequired();

        builder.Property(r => r.OrganizationId)
            .IsRequired();

        builder.Property(r => r.FileName)
            .IsRequired()
            .HasMaxLength(255);

        builder.Property(r => r.StoragePath)
            .IsRequired()
            .HasMaxLength(500);

        builder.Property(r => r.ContentType)
            .IsRequired()
            .HasMaxLength(100);

        builder.Property(r => r.FileSizeBytes)
            .IsRequired();

        builder.Property(r => r.Hash)
            .IsRequired()
            .HasMaxLength(64); // SHA256 hash length

        builder.Property(r => r.IsDefault)
            .IsRequired()
            .HasDefaultValue(false);

        builder.Property(r => r.CreatedAt)
            .IsRequired();

        builder.Property(r => r.UpdatedAt)
            .IsRequired();

        builder.Property(r => r.ArchivedAt)
            .IsRequired(false);

        // Relationships
        builder.HasOne(r => r.User)
            .WithMany()
            .HasForeignKey(r => r.UserId)
            .OnDelete(DeleteBehavior.Restrict);

        builder.HasOne(r => r.Organization)
            .WithMany()
            .HasForeignKey(r => r.OrganizationId)
            .OnDelete(DeleteBehavior.Restrict);

        // Indexes
        builder.HasIndex(r => r.UserId);
        builder.HasIndex(r => r.OrganizationId);
        builder.HasIndex(r => new { r.UserId, r.OrganizationId });
        builder.HasIndex(r => r.StoragePath)
            .IsUnique();
    }
}
