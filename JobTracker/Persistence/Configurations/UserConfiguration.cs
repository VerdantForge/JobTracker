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
        builder.Property(u => u.DisplayName).IsRequired().HasMaxLength(200);
        builder.Property(u => u.Active).HasDefaultValue(true);

        // Profile fields - stored as text with no length limit
        builder.Property(u => u.ProfileValues).HasColumnType("text");
        builder.Property(u => u.ProfileSkillsAndStrengths).HasColumnType("text");
        builder.Property(u => u.ProfileIndustriesAndRoles).HasColumnType("text");
        builder.Property(u => u.ProfileCareerAmbitions).HasColumnType("text");
    }
}
