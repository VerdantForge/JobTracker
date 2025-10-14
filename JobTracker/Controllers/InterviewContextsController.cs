using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class InterviewContextsController : ControllerBase
{
    private readonly JobTrackerDbContext _context;

    public InterviewContextsController(JobTrackerDbContext context)
    {
        _context = context;
    }

    // GET: api/interviewcontexts
    [HttpGet]
    public async Task<ActionResult<IEnumerable<InterviewContextDto>>> GetInterviewContexts(
        [FromQuery] Guid? organizationId = null,
        [FromQuery] Guid? jobPostingId = null,
        [FromQuery] Guid? jobApplicationId = null,
        [FromQuery] InterviewType? interviewType = null)
    {
        var query = _context.InterviewContexts
            .Include(ic => ic.JobPosting)
            .Include(ic => ic.Company)
            .Include(ic => ic.JobApplication)
            .Include(ic => ic.Questions)
            .Where(ic => ic.ArchivedAt == null);

        if (organizationId.HasValue)
        {
            query = query.Where(ic => ic.OrganizationId == organizationId.Value);
        }

        if (jobPostingId.HasValue)
        {
            query = query.Where(ic => ic.JobPostingId == jobPostingId.Value);
        }

        if (jobApplicationId.HasValue)
        {
            query = query.Where(ic => ic.JobApplicationId == jobApplicationId.Value);
        }

        if (interviewType.HasValue)
        {
            query = query.Where(ic => ic.InterviewType == interviewType.Value);
        }

        var contexts = await query.ToListAsync();
        return Ok(contexts.Select(c => c.ToDto()));
    }

    // GET: api/interviewcontexts/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<InterviewContextDto>> GetInterviewContext(Guid id)
    {
        var context = await _context.InterviewContexts
            .Include(ic => ic.JobPosting)
            .Include(ic => ic.Company)
            .Include(ic => ic.JobApplication)
            .Include(ic => ic.Questions)
            .FirstOrDefaultAsync(ic => ic.Id == id && ic.ArchivedAt == null);

        if (context == null)
        {
            return NotFound();
        }

        return Ok(context.ToDto());
    }

    // POST: api/interviewcontexts
    [HttpPost]
    public async Task<ActionResult<InterviewContextDto>> CreateInterviewContext(CreateInterviewContextDto createDto)
    {
        var context = createDto.ToEntity();

        _context.InterviewContexts.Add(context);
        await _context.SaveChangesAsync();

        // Reload with includes for response
        var created = await _context.InterviewContexts
            .Include(ic => ic.JobPosting)
            .Include(ic => ic.Company)
            .Include(ic => ic.JobApplication)
            .Include(ic => ic.Questions)
            .FirstAsync(ic => ic.Id == context.Id);

        return CreatedAtAction(nameof(GetInterviewContext), new { id = created.Id }, created.ToDto());
    }

    // PUT: api/interviewcontexts/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateInterviewContext(Guid id, UpdateInterviewContextDto updateDto)
    {
        var context = await _context.InterviewContexts
            .FirstOrDefaultAsync(ic => ic.Id == id && ic.ArchivedAt == null);

        if (context == null)
        {
            return NotFound();
        }

        // Update only provided fields
        if (updateDto.JobPostingId.HasValue)
        {
            context.JobPostingId = updateDto.JobPostingId.Value;
        }

        if (updateDto.CompanyId.HasValue)
        {
            context.CompanyId = updateDto.CompanyId.Value;
        }

        if (updateDto.JobApplicationId.HasValue)
        {
            context.JobApplicationId = updateDto.JobApplicationId.Value;
        }

        if (updateDto.InterviewType.HasValue)
        {
            context.InterviewType = updateDto.InterviewType.Value;
        }

        if (updateDto.Notes != null)
        {
            context.UpdateNotes(updateDto.Notes);
        }

        context.Touch();

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await InterviewContextExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/interviewcontexts/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteInterviewContext(Guid id)
    {
        var context = await _context.InterviewContexts
            .FirstOrDefaultAsync(ic => ic.Id == id && ic.ArchivedAt == null);

        if (context == null)
        {
            return NotFound();
        }

        context.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    private async Task<bool> InterviewContextExists(Guid id)
    {
        return await _context.InterviewContexts.AnyAsync(ic => ic.Id == id);
    }
}
