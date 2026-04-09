using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class JobPostingsController : ControllerBase
{
    private readonly JobTrackerDbContext _context;

    public JobPostingsController(JobTrackerDbContext context)
    {
        _context = context;
    }

    // GET: api/jobpostings
    [HttpGet]
    public async Task<ActionResult<IEnumerable<JobPostingDto>>> GetJobPostings()
    {
        var jobPostings = await _context.JobPostings
            .Include(jp => jp.Company)
            .Where(jp => jp.ArchivedAt == null)
            .ToListAsync();

        return Ok(jobPostings.Select(jp => jp.ToDto()));
    }

    // GET: api/jobpostings/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<JobPostingDto>> GetJobPosting(Guid id)
    {
        var jobPosting = await _context.JobPostings
            .Include(jp => jp.Company)
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        return Ok(jobPosting.ToDto());
    }

    // POST: api/jobpostings
    [HttpPost]
    public async Task<ActionResult<JobPostingDto>> CreateJobPosting(CreateJobPostingDto createJobPostingDto)
    {
        // Validate that Organization exists if provided (null means public/global posting)
        if (createJobPostingDto.OrganizationId.HasValue)
        {
            var organizationExists = await _context.Organizations
                .AnyAsync(o => o.Id == createJobPostingDto.OrganizationId.Value && o.ArchivedAt == null);
            if (!organizationExists)
            {
                return BadRequest("Organization not found or archived.");
            }
        }

        // Validate that the company exists
        if (createJobPostingDto.CompanyId.HasValue)
        {
            var companyExists = await _context.Companies
                .AnyAsync(c => c.Id == createJobPostingDto.CompanyId.Value && c.ArchivedAt == null);

            if (!companyExists)
            {
                return BadRequest("Company not found or archived.");
            }
        }

        try
        {
            var jobPosting = createJobPostingDto.ToEntity();

            _context.JobPostings.Add(jobPosting);
            await _context.SaveChangesAsync();

            // Load the company for the response
            await _context.Entry(jobPosting)
                .Reference(jp => jp.Company)
                .LoadAsync();

            return CreatedAtAction(nameof(GetJobPosting), new { id = jobPosting.Id }, jobPosting.ToDto());
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    // PUT: api/jobpostings/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateJobPosting(Guid id, UpdateJobPostingDto updateJobPostingDto)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        // Validate organization if provided (null means public/global posting)
        if (updateJobPostingDto.OrganizationId.HasValue)
        {
            var organizationExists = await _context.Organizations
                .AnyAsync(o => o.Id == updateJobPostingDto.OrganizationId.Value && o.ArchivedAt == null);
            if (!organizationExists)
            {
                return BadRequest("Organization not found or archived.");
            }
        }

        // Validate company if provided
        if (updateJobPostingDto.CompanyId.HasValue)
        {
            var companyExists = await _context.Companies
                .AnyAsync(c => c.Id == updateJobPostingDto.CompanyId.Value && c.ArchivedAt == null);

            if (!companyExists)
            {
                return BadRequest("Company not found or archived.");
            }
        }

        // Update only provided fields
        if (updateJobPostingDto.OrganizationId.HasValue)
        {
            jobPosting.OrganizationId = updateJobPostingDto.OrganizationId;
        }

        if (updateJobPostingDto.CompanyId.HasValue)
        {
            jobPosting.CompanyId = updateJobPostingDto.CompanyId.Value;
        }

        if (updateJobPostingDto.Title != null)
        {
            jobPosting.Title = updateJobPostingDto.Title;
        }

        if (updateJobPostingDto.Description != null)
        {
            jobPosting.Description = updateJobPostingDto.Description;
        }

        if (updateJobPostingDto.DescriptionLanguageCode != null)
        {
            jobPosting.DescriptionLanguageCode = updateJobPostingDto.DescriptionLanguageCode;
        }

        if (updateJobPostingDto.ApplicationLink != null)
        {
            jobPosting.ApplicationLink = updateJobPostingDto.ApplicationLink;
        }

        if (updateJobPostingDto.ApplicationType.HasValue)
        {
            jobPosting.ApplicationType = updateJobPostingDto.ApplicationType;
        }

        if (updateJobPostingDto.Location != null)
        {
            jobPosting.Location = updateJobPostingDto.Location;
        }

        if (updateJobPostingDto.WorkloadFte.HasValue)
        {
            jobPosting.WorkloadFte = updateJobPostingDto.WorkloadFte;
        }

        if (updateJobPostingDto.ContractType.HasValue)
        {
            jobPosting.ContractType = updateJobPostingDto.ContractType;
        }

        if (updateJobPostingDto.PublishedAt.HasValue)
        {
            jobPosting.PublishedAt = updateJobPostingDto.PublishedAt;
        }

        jobPosting.Touch();

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await JobPostingExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/jobpostings/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteJobPosting(Guid id)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        jobPosting.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // POST: api/jobpostings/{id}/external-ids
    [HttpPost("{id}/external-ids")]
    public async Task<IActionResult> AddExternalId(Guid id, AddExternalIdDto addExternalIdDto)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        try
        {
            var externalId = ExternalId.Create(addExternalIdDto.System, addExternalIdDto.Value);
            jobPosting.AddExternalId(externalId);
            await _context.SaveChangesAsync();

            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    // POST: api/jobpostings/{id}/salary-range
    [HttpPost("{id}/salary-range")]
    public async Task<IActionResult> SetSalaryRange(Guid id, SetSalaryRangeDto setSalaryRangeDto)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        try
        {
            var salaryRange = setSalaryRangeDto.ToEntity();
            jobPosting.SetSalaryRange(salaryRange);
            await _context.SaveChangesAsync();

            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    // POST: api/jobpostings/{id}/language-requirements
    [HttpPost("{id}/language-requirements")]
    public async Task<IActionResult> AddLanguageRequirement(Guid id, AddLanguageRequirementDto addLanguageRequirementDto)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt == null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        try
        {
            var languageRequirement = addLanguageRequirementDto.ToEntity();
            jobPosting.AddLanguageRequirement(languageRequirement);
            await _context.SaveChangesAsync();

            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    // GET: api/jobpostings/archived
    [HttpGet("archived")]
    public async Task<ActionResult<IEnumerable<JobPostingDto>>> GetArchivedJobPostings()
    {
        var jobPostings = await _context.JobPostings
            .Include(jp => jp.Company)
            .Where(jp => jp.ArchivedAt != null)
            .ToListAsync();

        return Ok(jobPostings.Select(jp => jp.ToDto()));
    }

    // POST: api/jobpostings/{id}/restore
    [HttpPost("{id}/restore")]
    public async Task<IActionResult> RestoreJobPosting(Guid id)
    {
        var jobPosting = await _context.JobPostings
            .FirstOrDefaultAsync(jp => jp.Id == id && jp.ArchivedAt != null);

        if (jobPosting == null)
        {
            return NotFound();
        }

        jobPosting.ArchivedAt = null;
        jobPosting.Touch();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // GET: api/jobpostings/search
    [HttpGet("search")]
    public async Task<ActionResult<IEnumerable<JobPostingDto>>> SearchJobPostings(
        [FromQuery] string? title = null,
        [FromQuery] string? location = null,
        [FromQuery] Guid? companyId = null,
        [FromQuery] ContractType? contractType = null,
        [FromQuery] ApplicationType? applicationType = null)
    {
        var query = _context.JobPostings
            .Include(jp => jp.Company)
            .Where(jp => jp.ArchivedAt == null);

        if (!string.IsNullOrWhiteSpace(title))
        {
            query = query.Where(jp => jp.Title.Contains(title));
        }

        if (!string.IsNullOrWhiteSpace(location))
        {
            query = query.Where(jp => jp.Location != null && jp.Location.Contains(location));
        }

        if (companyId.HasValue)
        {
            query = query.Where(jp => jp.CompanyId == companyId.Value);
        }

        if (contractType.HasValue)
        {
            query = query.Where(jp => jp.ContractType == contractType.Value);
        }

        if (applicationType.HasValue)
        {
            query = query.Where(jp => jp.ApplicationType == applicationType.Value);
        }

        var jobPostings = await query.ToListAsync();

        return Ok(jobPostings.Select(jp => jp.ToDto()));
    }

    private async Task<bool> JobPostingExists(Guid id)
    {
        return await _context.JobPostings.AnyAsync(e => e.Id == id);
    }
}
