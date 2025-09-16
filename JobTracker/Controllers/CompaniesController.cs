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
public class CompaniesController : ControllerBase
{
    private readonly JobTrackerDbContext _context;

    public CompaniesController(JobTrackerDbContext context)
    {
        _context = context;
    }

    // GET: api/companies
    [HttpGet]
    public async Task<ActionResult<IEnumerable<CompanyDto>>> GetCompanies()
    {
        var companies = await _context.Companies
            .Where(c => c.ArchivedAt == null)
            .ToListAsync();

        return Ok(companies.Select(c => c.ToDto()));
    }

    // GET: api/companies/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<CompanyDto>> GetCompany(Guid id)
    {
        var company = await _context.Companies
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt == null);

        if (company == null)
        {
            return NotFound();
        }

        return Ok(company.ToDto());
    }

    // POST: api/companies
    [HttpPost]
    public async Task<ActionResult<CompanyDto>> CreateCompany(CreateCompanyDto createCompanyDto)
    {
        var company = createCompanyDto.ToEntity();

        _context.Companies.Add(company);
        await _context.SaveChangesAsync();

        return CreatedAtAction(nameof(GetCompany), new { id = company.Id }, company.ToDto());
    }

    // PUT: api/companies/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateCompany(Guid id, UpdateCompanyDto updateCompanyDto)
    {
        var company = await _context.Companies
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt == null);

        if (company == null)
        {
            return NotFound();
        }

        // Update only provided fields
        if (updateCompanyDto.Name != null)
        {
            company.Name = updateCompanyDto.Name;
        }

        if (updateCompanyDto.Description != null)
        {
            company.Description = updateCompanyDto.Description;
        }

        if (updateCompanyDto.Location != null)
        {
            company.Location = updateCompanyDto.Location;
        }

        if (updateCompanyDto.EmployeeCount.HasValue)
        {
            company.EmployeeCount = updateCompanyDto.EmployeeCount.Value;
        }

        company.Touch();

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await CompanyExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/companies/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteCompany(Guid id)
    {
        var company = await _context.Companies
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt == null);

        if (company == null)
        {
            return NotFound();
        }

        company.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // POST: api/companies/{id}/external-ids
    [HttpPost("{id}/external-ids")]
    public async Task<IActionResult> AddExternalId(Guid id, AddExternalIdDto addExternalIdDto)
    {
        var company = await _context.Companies
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt == null);

        if (company == null)
        {
            return NotFound();
        }

        try
        {
            var externalId = ExternalId.Create(addExternalIdDto.System, addExternalIdDto.Value);
            company.AddExternalId(externalId);
            await _context.SaveChangesAsync();

            return NoContent();
        }
        catch (ArgumentException ex)
        {
            return BadRequest(ex.Message);
        }
    }

    // GET: api/companies/archived
    [HttpGet("archived")]
    public async Task<ActionResult<IEnumerable<CompanyDto>>> GetArchivedCompanies()
    {
        var companies = await _context.Companies
            .Where(c => c.ArchivedAt != null)
            .ToListAsync();

        return Ok(companies.Select(c => c.ToDto()));
    }

    // POST: api/companies/{id}/restore
    [HttpPost("{id}/restore")]
    public async Task<IActionResult> RestoreCompany(Guid id)
    {
        var company = await _context.Companies
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt != null);

        if (company == null)
        {
            return NotFound();
        }

        company.ArchivedAt = null;
        company.Touch();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // GET: api/companies/{id}/job-postings
    [HttpGet("{id}/job-postings")]
    public async Task<ActionResult<IEnumerable<JobPostingDto>>> GetCompanyJobPostings(Guid id)
    {
        var company = await _context.Companies
            .Include(c => c.JobPostings)
            .FirstOrDefaultAsync(c => c.Id == id && c.ArchivedAt == null);

        if (company == null)
        {
            return NotFound();
        }

        var activeJobPostings = company.JobPostings
            .Where(jp => jp.ArchivedAt == null)
            .Select(jp => jp.ToDto());

        return Ok(activeJobPostings);
    }

    private async Task<bool> CompanyExists(Guid id)
    {
        return await _context.Companies.AnyAsync(e => e.Id == id);
    }
}
