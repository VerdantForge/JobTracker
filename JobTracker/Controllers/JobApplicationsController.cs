using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using JobTracker.Services;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class JobApplicationsController : ControllerBase
{
    private readonly JobTrackerDbContext _context;
    private readonly IMessagePublisher _messagePublisher;
    private readonly IConfiguration _configuration;

    public JobApplicationsController(
        JobTrackerDbContext context,
        IMessagePublisher messagePublisher,
        IConfiguration configuration)
    {
        _context = context;
        _messagePublisher = messagePublisher;
        _configuration = configuration;
    }

    // GET: api/jobapplications
    [HttpGet]
    public async Task<ActionResult<IEnumerable<JobApplicationDto>>> GetJobApplications(
        [FromQuery] Guid? organizationId = null,
        [FromQuery] Guid? applicantUserId = null,
        [FromQuery] Guid? assignedToUserId = null,
        [FromQuery] Guid? jobPostingId = null,
        [FromQuery] ApplicationStatus? status = null)
    {
        var query = _context.JobApplications
            .Include(ja => ja.ApplicantUser)
            .Include(ja => ja.AssignedToUser)
            .Include(ja => ja.JobPosting)
                .ThenInclude(jp => jp!.Company)
            .Include(ja => ja.Resume)
            .Where(ja => ja.ArchivedAt == null);

        if (organizationId.HasValue)
        {
            query = query.Where(ja => ja.OrganizationId == organizationId.Value);
        }

        if (applicantUserId.HasValue)
        {
            query = query.Where(ja => ja.ApplicantUserId == applicantUserId.Value);
        }

        if (assignedToUserId.HasValue)
        {
            query = query.Where(ja => ja.AssignedToUserId == assignedToUserId.Value);
        }

        if (jobPostingId.HasValue)
        {
            query = query.Where(ja => ja.JobPostingId == jobPostingId.Value);
        }

        if (status.HasValue)
        {
            query = query.Where(ja => ja.Status == status.Value);
        }

        var jobApplications = await query
            .OrderByDescending(ja => ja.CreatedAt)
            .ToListAsync();

        return Ok(jobApplications.Select(ja => ja.ToDto()));
    }

    // GET: api/jobapplications/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<JobApplicationDto>> GetJobApplication(Guid id)
    {
        var jobApplication = await _context.JobApplications
            .Include(ja => ja.ApplicantUser)
            .Include(ja => ja.AssignedToUser)
            .Include(ja => ja.JobPosting)
                .ThenInclude(jp => jp!.Company)
            .Include(ja => ja.Resume)
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        return Ok(jobApplication.ToDto());
    }

    // POST: api/jobapplications
    [HttpPost]
    public async Task<ActionResult<JobApplicationDto>> CreateJobApplication(CreateJobApplicationDto createJobApplicationDto)
    {
        // Validate that Organization exists
        var organizationExists = await _context.Organizations
            .AnyAsync(o => o.Id == createJobApplicationDto.OrganizationId && o.ArchivedAt == null);
        if (!organizationExists)
        {
            return BadRequest("Organization not found or archived.");
        }

        // Validate that ApplicantUser exists and is of type Human
        var applicantUser = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == createJobApplicationDto.ApplicantUserId && u.ArchivedAt == null);
        if (applicantUser == null)
        {
            return BadRequest("Applicant user not found or archived.");
        }

        // Validate that only Human users can be applicants
        try
        {
            JobApplication.ValidateApplicantUserType(applicantUser);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(ex.Message);
        }

        // Validate that AssignedToUser exists if provided
        if (createJobApplicationDto.AssignedToUserId.HasValue)
        {
            var assignedUserExists = await _context.Users
                .AnyAsync(u => u.Id == createJobApplicationDto.AssignedToUserId.Value && u.ArchivedAt == null);
            if (!assignedUserExists)
            {
                return BadRequest("Assigned user not found or archived.");
            }
        }

        var jobPostingExists = await _context.JobPostings
            .AnyAsync(jp => jp.Id == createJobApplicationDto.JobPostingId && jp.ArchivedAt == null);
        if (!jobPostingExists)
        {
            return BadRequest("Job posting not found or archived.");
        }

        // Check for duplicate application within organization
        var existingApplication = await _context.JobApplications
            .AnyAsync(ja => ja.OrganizationId == createJobApplicationDto.OrganizationId &&
                          ja.ApplicantUserId == createJobApplicationDto.ApplicantUserId &&
                          ja.JobPostingId == createJobApplicationDto.JobPostingId &&
                          ja.ArchivedAt == null);
        if (existingApplication)
        {
            return BadRequest("User has already applied to this job posting within this organization.");
        }

        var jobApplication = createJobApplicationDto.ToEntity();

        // Auto-assign default resume if not explicitly provided
        if (!jobApplication.ResumeId.HasValue)
        {
            var defaultResume = await _context.Resumes
                .Where(r => r.UserId == createJobApplicationDto.ApplicantUserId &&
                           r.OrganizationId == createJobApplicationDto.OrganizationId &&
                           r.IsDefault &&
                           r.ArchivedAt == null)
                .OrderByDescending(r => r.CreatedAt)
                .FirstOrDefaultAsync();

            if (defaultResume != null)
            {
                jobApplication.ResumeId = defaultResume.Id;
            }
        }

        _context.JobApplications.Add(jobApplication);
        await _context.SaveChangesAsync();

        // Reload with navigation properties
        await _context.Entry(jobApplication)
            .Reference(ja => ja.ApplicantUser)
            .LoadAsync();
        await _context.Entry(jobApplication)
            .Reference(ja => ja.AssignedToUser)
            .LoadAsync();
        await _context.Entry(jobApplication)
            .Reference(ja => ja.JobPosting)
            .LoadAsync();
        if (jobApplication.JobPosting != null)
        {
            await _context.Entry(jobApplication.JobPosting)
                .Reference(jp => jp.Company)
                .LoadAsync();
        }
        await _context.Entry(jobApplication)
            .Reference(ja => ja.Resume)
            .LoadAsync();

        return CreatedAtAction(nameof(GetJobApplication), new { id = jobApplication.Id }, jobApplication.ToDto());
    }

    // PUT: api/jobapplications/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateJobApplication(Guid id, UpdateJobApplicationDto updateJobApplicationDto)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        // Update only provided fields
        if (updateJobApplicationDto.Status.HasValue)
        {
            jobApplication.UpdateStatus(updateJobApplicationDto.Status.Value);
        }

        if (updateJobApplicationDto.Notes != null)
        {
            jobApplication.Notes = updateJobApplicationDto.Notes;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.CoverLetter != null)
        {
            jobApplication.CoverLetter = updateJobApplicationDto.CoverLetter;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.ResumeId.HasValue)
        {
            jobApplication.ResumeId = updateJobApplicationDto.ResumeId;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.ApplicationSource != null)
        {
            jobApplication.ApplicationSource = updateJobApplicationDto.ApplicationSource;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.ExpectedSalaryMin.HasValue)
        {
            jobApplication.ExpectedSalaryMin = updateJobApplicationDto.ExpectedSalaryMin;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.ExpectedSalaryMax.HasValue)
        {
            jobApplication.ExpectedSalaryMax = updateJobApplicationDto.ExpectedSalaryMax;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.SalaryCurrency != null)
        {
            jobApplication.SalaryCurrency = updateJobApplicationDto.SalaryCurrency;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.NextFollowUpAt.HasValue)
        {
            jobApplication.NextFollowUpAt = updateJobApplicationDto.NextFollowUpAt;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.InterviewDate.HasValue)
        {
            jobApplication.InterviewDate = updateJobApplicationDto.InterviewDate;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.InterviewNotes != null)
        {
            jobApplication.InterviewNotes = updateJobApplicationDto.InterviewNotes;
            jobApplication.Touch();
        }

        if (updateJobApplicationDto.InterviewType != null)
        {
            jobApplication.InterviewType = updateJobApplicationDto.InterviewType;
            jobApplication.Touch();
        }

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await JobApplicationExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/jobapplications/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteJobApplication(Guid id)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // PATCH: api/jobapplications/{id}/status
    [HttpPatch("{id}/status")]
    public async Task<IActionResult> UpdateApplicationStatus(Guid id, UpdateApplicationStatusDto updateStatusDto)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.UpdateStatus(updateStatusDto.Status);
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // POST: api/jobapplications/{id}/notes
    [HttpPost("{id}/notes")]
    public async Task<IActionResult> AddNote(Guid id, AddApplicationNoteDto addNoteDto)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.AddNote(addNoteDto.Note);
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // PUT: api/jobapplications/{id}/followup
    [HttpPut("{id}/followup")]
    public async Task<IActionResult> ScheduleFollowUp(Guid id, ScheduleFollowUpDto scheduleFollowUpDto)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.ScheduleFollowUp(scheduleFollowUpDto.FollowUpDate);
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // POST: api/jobapplications/{id}/followup
    [HttpPost("{id}/followup")]
    public async Task<IActionResult> RecordFollowUp(Guid id, RecordFollowUpDto recordFollowUpDto)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.RecordFollowUp(recordFollowUpDto.Notes);
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // GET: api/jobapplications/archived
    [HttpGet("archived")]
    public async Task<ActionResult<IEnumerable<JobApplicationDto>>> GetArchivedJobApplications()
    {
        var jobApplications = await _context.JobApplications
            .Include(ja => ja.ApplicantUser)
            .Include(ja => ja.AssignedToUser)
            .Include(ja => ja.JobPosting)
                .ThenInclude(jp => jp!.Company)
            .Include(ja => ja.Resume)
            .Where(ja => ja.ArchivedAt != null)
            .OrderByDescending(ja => ja.ArchivedAt)
            .ToListAsync();

        return Ok(jobApplications.Select(ja => ja.ToDto()));
    }

    // POST: api/jobapplications/{id}/restore
    [HttpPost("{id}/restore")]
    public async Task<IActionResult> RestoreJobApplication(Guid id)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt != null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.ArchivedAt = null;
        jobApplication.Touch();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // PUT: api/jobapplications/{id}/assign
    [HttpPut("{id}/assign")]
    public async Task<IActionResult> AssignJobApplication(Guid id, [FromBody] Guid? assignedToUserId)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        // Load assigned user to check type
        User? assignedUser = null;
        if (assignedToUserId.HasValue)
        {
            assignedUser = await _context.Users
                .FirstOrDefaultAsync(u => u.Id == assignedToUserId.Value && u.ArchivedAt == null);
            if (assignedUser == null)
            {
                return BadRequest("Assigned user not found or archived.");
            }
        }

        // Update assignment
        jobApplication.AssignTo(assignedToUserId);
        await _context.SaveChangesAsync();

        // Publish message if assigned to AI user
        if (assignedUser?.Type == UserType.AI)
        {
            var message = new JobApplicationAssignedMessage(
                jobApplication.Id,
                assignedUser.Id,
                DateTimeOffset.UtcNow
            );

            var queueName = _configuration["RabbitMQ:Queues:JobApplicationAssignedToAi"]
                ?? "job-application-assigned-to-ai";

            await _messagePublisher.PublishAsync(queueName, message);
        }

        return NoContent();
    }

    // POST: api/jobapplications/{id}/submit
    [HttpPost("{id}/submit")]
    public async Task<IActionResult> SubmitJobApplication(Guid id)
    {
        var jobApplication = await _context.JobApplications
            .FirstOrDefaultAsync(ja => ja.Id == id && ja.ArchivedAt == null);

        if (jobApplication == null)
        {
            return NotFound();
        }

        jobApplication.Submit();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // GET: api/jobapplications/stats
    [HttpGet("stats")]
    public async Task<ActionResult> GetApplicationStats(
        [FromQuery] Guid? organizationId = null,
        [FromQuery] Guid? applicantUserId = null)
    {
        var query = _context.JobApplications
            .Where(ja => ja.ArchivedAt == null);

        if (organizationId.HasValue)
        {
            query = query.Where(ja => ja.OrganizationId == organizationId.Value);
        }

        if (applicantUserId.HasValue)
        {
            query = query.Where(ja => ja.ApplicantUserId == applicantUserId.Value);
        }

        var stats = await query
            .GroupBy(ja => ja.Status)
            .Select(g => new { Status = g.Key, Count = g.Count() })
            .ToListAsync();

        var totalApplications = stats.Sum(s => s.Count);

        return Ok(new
        {
            TotalApplications = totalApplications,
            StatusBreakdown = stats,
            SuccessRate = totalApplications > 0
                ? stats.Where(s => s.Status == ApplicationStatus.Hired).Sum(s => s.Count) * 100.0 / totalApplications
                : 0.0
        });
    }

    private async Task<bool> JobApplicationExists(Guid id)
    {
        return await _context.JobApplications.AnyAsync(e => e.Id == id);
    }
}
