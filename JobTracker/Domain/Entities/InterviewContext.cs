using JobTracker.Domain.ValueObjects;

namespace JobTracker.Domain.Entities;

public enum InterviewType
{
    Simulated = 0,
    Real = 1
}

public class InterviewContext : BaseEntity
{
    public Guid OrganizationId { get; set; }
    public Guid? JobPostingId { get; set; }
    public Guid? CompanyId { get; set; }
    public Guid? JobApplicationId { get; set; }
    public InterviewType InterviewType { get; set; } = InterviewType.Simulated;
    public string? Notes { get; set; }

    // Navigation properties
    public JobPosting? JobPosting { get; set; }
    public Company? Company { get; set; }
    public JobApplication? JobApplication { get; set; }
    private readonly List<InterviewQuestion> _questions = new();
    public IReadOnlyCollection<InterviewQuestion> Questions => _questions.AsReadOnly();

    public void AddQuestion(InterviewQuestion question)
    {
        if (_questions.Any(q => q.Question == question.Question && q.ArchivedAt == null))
        {
            return; // Don't add duplicate questions
        }

        _questions.Add(question);
        Touch();
    }

    public void RemoveQuestion(InterviewQuestion question)
    {
        question.Archive();
        Touch();
    }

    public void UpdateNotes(string? notes)
    {
        Notes = notes;
        Touch();
    }
}
