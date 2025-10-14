using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OrganizationsController : ControllerBase
{
    private readonly JobTrackerDbContext _context;
    private readonly ILogger<OrganizationsController> _logger;

    public OrganizationsController(JobTrackerDbContext context, ILogger<OrganizationsController> logger)
    {
        _context = context;
        _logger = logger;
    }

    /// <summary>
    /// Get all organizations
    /// </summary>
    [HttpGet]
    public async Task<ActionResult<IEnumerable<OrganizationDto>>> GetOrganizations()
    {
        var organizations = await _context.Organizations
            .OrderBy(o => o.Name)
            .ToListAsync();

        return Ok(organizations.Select(o => o.ToDto()));
    }

    /// <summary>
    /// Get organization by ID
    /// </summary>
    [HttpGet("{id}")]
    public async Task<ActionResult<OrganizationDto>> GetOrganization(Guid id)
    {
        var organization = await _context.Organizations.FindAsync(id);

        if (organization == null)
        {
            return NotFound();
        }

        return Ok(organization.ToDto());
    }

    /// <summary>
    /// Create a new organization
    /// </summary>
    [HttpPost]
    public async Task<ActionResult<OrganizationDto>> CreateOrganization(CreateOrganizationDto dto)
    {
        var organization = dto.ToEntity();

        _context.Organizations.Add(organization);
        await _context.SaveChangesAsync();

        return CreatedAtAction(nameof(GetOrganization), new { id = organization.Id }, organization.ToDto());
    }

    /// <summary>
    /// Update an organization
    /// </summary>
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateOrganization(Guid id, UpdateOrganizationDto dto)
    {
        var organization = await _context.Organizations.FindAsync(id);

        if (organization == null)
        {
            return NotFound();
        }

        organization.Name = dto.Name;
        organization.Touch();

        await _context.SaveChangesAsync();

        return NoContent();
    }

    /// <summary>
    /// Delete (archive) an organization
    /// </summary>
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteOrganization(Guid id)
    {
        var organization = await _context.Organizations.FindAsync(id);

        if (organization == null)
        {
            return NotFound();
        }

        organization.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    /// <summary>
    /// Get all members of an organization
    /// </summary>
    [HttpGet("{id}/members")]
    public async Task<ActionResult<IEnumerable<UserOrganizationDetailDto>>> GetOrganizationMembers(Guid id)
    {
        var organization = await _context.Organizations.FindAsync(id);

        if (organization == null)
        {
            return NotFound();
        }

        var memberships = await _context.UserOrganizations
            .Include(uo => uo.User)
            .Include(uo => uo.Organization)
            .Where(uo => uo.OrganizationId == id)
            .OrderBy(uo => uo.User.DisplayName)
            .ToListAsync();

        return Ok(memberships.Select(m => m.ToDetailDto()));
    }

    /// <summary>
    /// Add a user to an organization
    /// </summary>
    [HttpPost("{id}/members")]
    public async Task<ActionResult<UserOrganizationDto>> AddMember(Guid id, CreateUserOrganizationDto dto)
    {
        if (id != dto.OrganizationId)
        {
            return BadRequest("Organization ID in URL must match Organization ID in request body");
        }

        var organization = await _context.Organizations.FindAsync(id);
        if (organization == null)
        {
            return NotFound("Organization not found");
        }

        var user = await _context.Users.FindAsync(dto.UserId);
        if (user == null)
        {
            return NotFound("User not found");
        }

        // Check if membership already exists
        var existingMembership = await _context.UserOrganizations
            .IgnoreQueryFilters()
            .FirstOrDefaultAsync(uo => uo.UserId == dto.UserId && uo.OrganizationId == dto.OrganizationId);

        if (existingMembership != null)
        {
            if (existingMembership.IsActive)
            {
                return Conflict("User is already a member of this organization");
            }
            else
            {
                // Reactivate archived membership
                existingMembership.ArchivedAt = null;
                existingMembership.Role = dto.Role;
                await _context.SaveChangesAsync();
                return Ok(existingMembership.ToDto());
            }
        }

        var membership = dto.ToEntity();
        _context.UserOrganizations.Add(membership);
        await _context.SaveChangesAsync();

        return CreatedAtAction(
            nameof(GetMembership),
            new { organizationId = id, userId = dto.UserId },
            membership.ToDto());
    }

    /// <summary>
    /// Get a specific membership
    /// </summary>
    [HttpGet("{organizationId}/members/{userId}")]
    public async Task<ActionResult<UserOrganizationDetailDto>> GetMembership(Guid organizationId, Guid userId)
    {
        var membership = await _context.UserOrganizations
            .Include(uo => uo.User)
            .Include(uo => uo.Organization)
            .FirstOrDefaultAsync(uo => uo.OrganizationId == organizationId && uo.UserId == userId);

        if (membership == null)
        {
            return NotFound();
        }

        return Ok(membership.ToDetailDto());
    }

    /// <summary>
    /// Update a user's role in an organization
    /// </summary>
    [HttpPut("{organizationId}/members/{userId}")]
    public async Task<IActionResult> UpdateMembership(Guid organizationId, Guid userId, UpdateUserOrganizationDto dto)
    {
        var membership = await _context.UserOrganizations
            .FirstOrDefaultAsync(uo => uo.OrganizationId == organizationId && uo.UserId == userId);

        if (membership == null)
        {
            return NotFound();
        }

        membership.Role = dto.Role;
        await _context.SaveChangesAsync();

        return NoContent();
    }

    /// <summary>
    /// Remove a user from an organization (archive membership)
    /// </summary>
    [HttpDelete("{organizationId}/members/{userId}")]
    public async Task<IActionResult> RemoveMember(Guid organizationId, Guid userId)
    {
        var membership = await _context.UserOrganizations
            .FirstOrDefaultAsync(uo => uo.OrganizationId == organizationId && uo.UserId == userId);

        if (membership == null)
        {
            return NotFound();
        }

        membership.ArchivedAt = DateTime.UtcNow;
        await _context.SaveChangesAsync();

        return NoContent();
    }
}
