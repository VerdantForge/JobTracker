using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class UserConfiguration : IEntityTypeConfiguration<User>
{
    public void Configure(EntityTypeBuilder<User> builder)
    {
        builder.ToTable("Users");
        builder.HasKey(u => u.Id);

        // Clerk authentication fields
        builder.Property(u => u.ClerkUserId).HasMaxLength(100);
        builder.HasIndex(u => u.ClerkUserId).IsUnique();
        builder.Property(u => u.Email).HasMaxLength(255);

        builder.Property(u => u.DisplayName).IsRequired().HasMaxLength(200);
        builder.Property(u => u.Active).HasDefaultValue(true);

        // User description - stored as text with no length limit (YAML format)
        builder.Property(u => u.UserDescription).HasColumnType("text");
    }
}
