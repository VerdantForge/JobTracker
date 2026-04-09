using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class UserOrganizationConfiguration : IEntityTypeConfiguration<UserOrganization>
{
    public void Configure(EntityTypeBuilder<UserOrganization> builder)
    {
        builder.ToTable("UserOrganizations");

        // Composite primary key
        builder.HasKey(uo => new { uo.UserId, uo.OrganizationId });

        builder.Property(uo => uo.Role)
            .IsRequired()
            .HasConversion<string>();

        builder.Property(uo => uo.JoinedAt)
            .IsRequired();

        builder.Property(uo => uo.ArchivedAt);

        // Relationships
        builder.HasOne(uo => uo.User)
            .WithMany(u => u.UserOrganizations)
            .HasForeignKey(uo => uo.UserId)
            .OnDelete(DeleteBehavior.Cascade);

        builder.HasOne(uo => uo.Organization)
            .WithMany(o => o.UserOrganizations)
            .HasForeignKey(uo => uo.OrganizationId)
            .OnDelete(DeleteBehavior.Cascade);

        // Indexes for common queries
        builder.HasIndex(uo => uo.UserId);
        builder.HasIndex(uo => uo.OrganizationId);
        builder.HasIndex(uo => uo.Role);

        // Filter out archived memberships by default
        builder.HasQueryFilter(uo => uo.ArchivedAt == null);
    }
}
