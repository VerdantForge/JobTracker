using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class InterviewQuestionsController : ControllerBase
{
    private readonly JobTrackerDbContext _context;

    public InterviewQuestionsController(JobTrackerDbContext context)
    {
        _context = context;
    }

    // GET: api/interviewquestions
    [HttpGet]
    public async Task<ActionResult<IEnumerable<InterviewQuestionDto>>> GetInterviewQuestions(
        [FromQuery] Guid? interviewContextId = null,
        [FromQuery] GeneratedBy? generatedBy = null)
    {
        var query = _context.InterviewQuestions
            .Include(iq => iq.InterviewContext)
            .Where(iq => iq.ArchivedAt == null);

        if (interviewContextId.HasValue)
        {
            query = query.Where(iq => iq.InterviewContextId == interviewContextId.Value);
        }

        if (generatedBy.HasValue)
        {
            query = query.Where(iq => iq.GeneratedBy == generatedBy.Value);
        }

        var questions = await query.ToListAsync();
        return Ok(questions.Select(q => q.ToDto()));
    }

    // GET: api/interviewquestions/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<InterviewQuestionDto>> GetInterviewQuestion(Guid id)
    {
        var question = await _context.InterviewQuestions
            .Include(iq => iq.InterviewContext)
            .FirstOrDefaultAsync(iq => iq.Id == id && iq.ArchivedAt == null);

        if (question == null)
        {
            return NotFound();
        }

        return Ok(question.ToDto());
    }

    // GET: api/interviewquestions/for-organization/{organizationId}
    // Special endpoint for CandidateRepresenter.Bot to get all Q&As for an organization
    [HttpGet("for-organization/{organizationId}")]
    public async Task<ActionResult<IEnumerable<InterviewQuestionDto>>> GetQuestionsForOrganization(
        Guid organizationId,
        [FromQuery] Guid? jobPostingId = null,
        [FromQuery] Guid? companyId = null,
        [FromQuery] InterviewType? interviewType = null)
    {
        var query = _context.InterviewQuestions
            .Include(iq => iq.InterviewContext)
                .ThenInclude(ic => ic.JobPosting)
            .Include(iq => iq.InterviewContext)
                .ThenInclude(ic => ic.Company)
            .Include(iq => iq.InterviewContext)
                .ThenInclude(ic => ic.JobApplication)
            .Where(iq => iq.ArchivedAt == null)
            .Where(iq => iq.InterviewContext.OrganizationId == organizationId);

        if (jobPostingId.HasValue)
        {
            query = query.Where(iq => iq.InterviewContext.JobPostingId == jobPostingId.Value);
        }

        if (companyId.HasValue)
        {
            query = query.Where(iq => iq.InterviewContext.CompanyId == companyId.Value);
        }

        if (interviewType.HasValue)
        {
            query = query.Where(iq => iq.InterviewContext.InterviewType == interviewType.Value);
        }

        var questions = await query.ToListAsync();
        return Ok(questions.Select(q => q.ToDto()));
    }

    // GET: api/interviewcontexts/{contextId}/questions
    [HttpGet("/api/interviewcontexts/{contextId}/questions")]
    public async Task<ActionResult<IEnumerable<InterviewQuestionDto>>> GetQuestionsForContext(Guid contextId)
    {
        var context = await _context.InterviewContexts
            .Include(ic => ic.Questions)
            .FirstOrDefaultAsync(ic => ic.Id == contextId && ic.ArchivedAt == null);

        if (context == null)
        {
            return NotFound();
        }

        var questions = context.Questions.Where(q => q.ArchivedAt == null);
        return Ok(questions.Select(q => q.ToDto()));
    }

    // POST: api/interviewquestions
    [HttpPost]
    public async Task<ActionResult<InterviewQuestionDto>> CreateInterviewQuestion(CreateInterviewQuestionDto createDto)
    {
        // Verify the interview context exists
        var contextExists = await _context.InterviewContexts
            .AnyAsync(ic => ic.Id == createDto.InterviewContextId && ic.ArchivedAt == null);

        if (!contextExists)
        {
            return BadRequest("Interview context not found");
        }

        var question = createDto.ToEntity();

        _context.InterviewQuestions.Add(question);
        await _context.SaveChangesAsync();

        // Reload with includes for response
        var created = await _context.InterviewQuestions
            .Include(iq => iq.InterviewContext)
            .FirstAsync(iq => iq.Id == question.Id);

        return CreatedAtAction(nameof(GetInterviewQuestion), new { id = created.Id }, created.ToDto());
    }

    // PUT: api/interviewquestions/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateInterviewQuestion(Guid id, UpdateInterviewQuestionDto updateDto)
    {
        var question = await _context.InterviewQuestions
            .FirstOrDefaultAsync(iq => iq.Id == id && iq.ArchivedAt == null);

        if (question == null)
        {
            return NotFound();
        }

        // Update only provided fields
        if (updateDto.Question != null)
        {
            question.UpdateQuestion(updateDto.Question);
        }

        if (updateDto.Answer != null)
        {
            question.UpdateAnswer(
                updateDto.Answer,
                updateDto.GeneratedBy ?? question.GeneratedBy,
                updateDto.ConfidenceScore ?? question.ConfidenceScore
            );
        }
        else if (updateDto.GeneratedBy.HasValue || updateDto.ConfidenceScore.HasValue)
        {
            // Update only GeneratedBy or ConfidenceScore without changing answer
            question.GeneratedBy = updateDto.GeneratedBy ?? question.GeneratedBy;
            question.ConfidenceScore = updateDto.ConfidenceScore ?? question.ConfidenceScore;
            question.Touch();
        }

        if (updateDto.Notes != null)
        {
            question.UpdateNotes(updateDto.Notes);
        }

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await InterviewQuestionExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/interviewquestions/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteInterviewQuestion(Guid id)
    {
        var question = await _context.InterviewQuestions
            .FirstOrDefaultAsync(iq => iq.Id == id && iq.ArchivedAt == null);

        if (question == null)
        {
            return NotFound();
        }

        question.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    private async Task<bool> InterviewQuestionExists(Guid id)
    {
        return await _context.InterviewQuestions.AnyAsync(iq => iq.Id == id);
    }
}
