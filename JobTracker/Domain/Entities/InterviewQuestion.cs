namespace JobTracker.Domain.Entities;

public enum GeneratedBy
{
    Human = 0,
    AI = 1
}

public class InterviewQuestion : BaseEntity
{
    public Guid InterviewContextId { get; set; }
    public string Question { get; set; } = string.Empty;
    public string Answer { get; set; } = string.Empty;
    public GeneratedBy GeneratedBy { get; set; } = GeneratedBy.Human;
    public decimal? ConfidenceScore { get; set; }
    public string? Notes { get; set; }

    // Navigation properties
    public InterviewContext? InterviewContext { get; set; }

    public void UpdateAnswer(string answer, GeneratedBy generatedBy = GeneratedBy.Human, decimal? confidenceScore = null)
    {
        Answer = answer;
        GeneratedBy = generatedBy;
        ConfidenceScore = confidenceScore;
        Touch();
    }

    public void UpdateQuestion(string question)
    {
        Question = question;
        Touch();
    }

    public void UpdateNotes(string? notes)
    {
        Notes = notes;
        Touch();
    }

    public bool IsAIGenerated() => GeneratedBy == GeneratedBy.AI;

    public bool HasHighConfidence() => ConfidenceScore.HasValue && ConfidenceScore.Value >= 0.8m;
}
