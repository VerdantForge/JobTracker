using JobTracker.Domain.Entities;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace JobTracker.Persistence.Configurations;

public class InterviewQuestionConfiguration : IEntityTypeConfiguration<InterviewQuestion>
{
    public void Configure(EntityTypeBuilder<InterviewQuestion> builder)
    {
        builder.ToTable("InterviewQuestions");
        builder.HasKey(iq => iq.Id);

        builder.Property(iq => iq.InterviewContextId).IsRequired();
        builder.Property(iq => iq.Question).IsRequired().HasMaxLength(1000);
        builder.Property(iq => iq.Answer).IsRequired().HasMaxLength(4000);
        builder.Property(iq => iq.GeneratedBy).IsRequired();
        builder.Property(iq => iq.ConfidenceScore).HasPrecision(3, 2);
        builder.Property(iq => iq.Notes).HasMaxLength(1000);

        // Foreign key relationship
        builder.HasOne(iq => iq.InterviewContext)
            .WithMany(ic => ic.Questions)
            .HasForeignKey(iq => iq.InterviewContextId)
            .OnDelete(DeleteBehavior.Cascade);

        // Indexes for common queries
        builder.HasIndex(iq => iq.InterviewContextId);
        builder.HasIndex(iq => iq.GeneratedBy);
    }
}
