using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class UsersController : ControllerBase
{
    private readonly JobTrackerDbContext _context;

    public UsersController(JobTrackerDbContext context)
    {
        _context = context;
    }

    // GET: api/users
    [HttpGet]
    public async Task<ActionResult<IEnumerable<UserDto>>> GetUsers()
    {
        var users = await _context.Users
            .Where(u => u.ArchivedAt == null)
            .ToListAsync();

        return Ok(users.Select(u => u.ToDto()));
    }

    // GET: api/users/{id}
    [HttpGet("{id}")]
    public async Task<ActionResult<UserDto>> GetUser(Guid id)
    {
        var user = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == id && u.ArchivedAt == null);

        if (user == null)
        {
            return NotFound();
        }

        return Ok(user.ToDto());
    }

    // POST: api/users
    [HttpPost]
    public async Task<ActionResult<UserDto>> CreateUser(CreateUserDto createUserDto)
    {
        var user = createUserDto.ToEntity();

        _context.Users.Add(user);
        await _context.SaveChangesAsync();

        return CreatedAtAction(nameof(GetUser), new { id = user.Id }, user.ToDto());
    }

    // PUT: api/users/{id}
    [HttpPut("{id}")]
    public async Task<IActionResult> UpdateUser(Guid id, UpdateUserDto updateUserDto)
    {
        var user = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == id && u.ArchivedAt == null);

        if (user == null)
        {
            return NotFound();
        }

        // Update only provided fields
        if (updateUserDto.DisplayName != null)
        {
            user.DisplayName = updateUserDto.DisplayName;
        }

        if (updateUserDto.Type.HasValue)
        {
            user.Type = updateUserDto.Type.Value;
        }

        if (updateUserDto.Active.HasValue)
        {
            user.Active = updateUserDto.Active.Value;
        }

        if (updateUserDto.UserDescription != null)
        {
            user.UserDescription = updateUserDto.UserDescription;
        }

        if (updateUserDto.FullName != null)
        {
            user.FullName = updateUserDto.FullName;
        }

        if (updateUserDto.Email != null)
        {
            user.Email = updateUserDto.Email;
        }

        if (updateUserDto.Phone != null)
        {
            user.Phone = updateUserDto.Phone;
        }

        if (updateUserDto.MailingAddress != null)
        {
            user.MailingAddress = updateUserDto.MailingAddress;
        }

        if (updateUserDto.Nationalities != null)
        {
            user.Nationalities = updateUserDto.Nationalities;
        }

        if (updateUserDto.VehicleLicences != null)
        {
            user.VehicleLicences = updateUserDto.VehicleLicences;
        }

        user.Touch();

        try
        {
            await _context.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            if (!await UserExists(id))
            {
                return NotFound();
            }
            throw;
        }

        return NoContent();
    }

    // DELETE: api/users/{id}
    [HttpDelete("{id}")]
    public async Task<IActionResult> DeleteUser(Guid id)
    {
        var user = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == id && u.ArchivedAt == null);

        if (user == null)
        {
            return NotFound();
        }

        user.Archive();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    // GET: api/users/archived
    [HttpGet("archived")]
    public async Task<ActionResult<IEnumerable<UserDto>>> GetArchivedUsers()
    {
        var users = await _context.Users
            .Where(u => u.ArchivedAt != null)
            .ToListAsync();

        return Ok(users.Select(u => u.ToDto()));
    }

    // POST: api/users/{id}/restore
    [HttpPost("{id}/restore")]
    public async Task<IActionResult> RestoreUser(Guid id)
    {
        var user = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == id && u.ArchivedAt != null);

        if (user == null)
        {
            return NotFound();
        }

        user.ArchivedAt = null;
        user.Touch();
        await _context.SaveChangesAsync();

        return NoContent();
    }

    private async Task<bool> UserExists(Guid id)
    {
        return await _context.Users.AnyAsync(e => e.Id == id);
    }
}
