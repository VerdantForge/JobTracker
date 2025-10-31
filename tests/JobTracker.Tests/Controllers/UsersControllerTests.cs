using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Tests.Infrastructure;

namespace JobTracker.Tests.Controllers;

public class UsersControllerTests : ControllerTestBase
{
    private readonly JsonSerializerOptions _jsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase
    };

    public UsersControllerTests(SharedPostgreSqlFixture fixture) : base(fixture)
    {
    }

    [Fact]
    public async Task GetUsers_ReturnsActiveUsers_WhenUsersExist()
    {
        // Arrange
        await SeedDatabase();

        var user1 = new User { DisplayName = "Test User 1", Type = UserType.Human, Active = true };
        var user2 = new User { DisplayName = "Test User 2", Type = UserType.AI, Active = false };
        var archivedUser = new User { DisplayName = "Archived User", Type = UserType.Human, Active = true };
        archivedUser.Archive();

        Context.Users.AddRange(user1, user2, archivedUser);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.GetAsync("/api/Users");

        // Assert
        response.EnsureSuccessStatusCode();
        var users = await response.Content.ReadFromJsonAsync<UserDto[]>(_jsonOptions);

        Assert.NotNull(users);
        Assert.Equal(2, users.Length);
        Assert.Contains(users, u => u.DisplayName == "Test User 1");
        Assert.Contains(users, u => u.DisplayName == "Test User 2");
        Assert.DoesNotContain(users, u => u.DisplayName == "Archived User");
    }

    [Fact]
    public async Task GetUsers_ReturnsEmptyArray_WhenNoActiveUsers()
    {
        // Arrange
        await SeedDatabase();

        // Act
        var response = await Client.GetAsync("/api/Users");

        // Assert
        response.EnsureSuccessStatusCode();
        var users = await response.Content.ReadFromJsonAsync<UserDto[]>(_jsonOptions);

        Assert.NotNull(users);
        Assert.Empty(users);
    }

    [Fact]
    public async Task GetUser_ReturnsUser_WhenUserExists()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Test User", Type = UserType.Human, Active = true };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.GetAsync($"/api/Users/{user.Id}");

        // Assert
        response.EnsureSuccessStatusCode();
        var userDto = await response.Content.ReadFromJsonAsync<UserDto>(_jsonOptions);

        Assert.NotNull(userDto);
        Assert.Equal(user.Id, userDto.Id);
        Assert.Equal(user.DisplayName, userDto.DisplayName);
        Assert.Equal(user.Type, userDto.Type);
        Assert.Equal(user.Active, userDto.Active);
    }

    [Fact]
    public async Task GetUser_ReturnsNotFound_WhenUserDoesNotExist()
    {
        // Arrange
        await SeedDatabase();
        var nonExistentId = Guid.NewGuid();

        // Act
        var response = await Client.GetAsync($"/api/Users/{nonExistentId}");

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task GetUser_ReturnsNotFound_WhenUserIsArchived()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Archived User", Type = UserType.Human, Active = true };
        user.Archive();
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.GetAsync($"/api/Users/{user.Id}");

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task CreateUser_ReturnsCreated_WithValidData()
    {
        // Arrange
        await SeedDatabase();

        var createUserDto = new CreateUserDto("New User", UserType.AI, false);

        // Act
        var response = await Client.PostAsJsonAsync("/api/Users", createUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);

        var userDto = await response.Content.ReadFromJsonAsync<UserDto>(_jsonOptions);
        Assert.NotNull(userDto);
        Assert.Equal("New User", userDto.DisplayName);
        Assert.Equal(UserType.AI, userDto.Type);
        Assert.False(userDto.Active);
        Assert.Null(userDto.ArchivedAt);

        // Verify location header
        Assert.NotNull(response.Headers.Location);
        Assert.Contains($"/api/Users/{userDto.Id}", response.Headers.Location.ToString());

        // Verify user exists in database
        var dbUser = await Context.Users.FindAsync(userDto.Id);
        Assert.NotNull(dbUser);
        Assert.Equal("New User", dbUser.DisplayName);
    }

    [Fact]
    public async Task CreateUser_UsesDefaults_WhenOptionalFieldsNotProvided()
    {
        // Arrange
        await SeedDatabase();

        var createUserDto = new CreateUserDto("Default User");

        // Act
        var response = await Client.PostAsJsonAsync("/api/Users", createUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);

        var userDto = await response.Content.ReadFromJsonAsync<UserDto>(_jsonOptions);
        Assert.NotNull(userDto);
        Assert.Equal("Default User", userDto.DisplayName);
        Assert.Equal(UserType.Human, userDto.Type);
        Assert.True(userDto.Active);
    }

    [Fact]
    public async Task UpdateUser_ReturnsNoContent_WithValidData()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Original Name", Type = UserType.Human, Active = true };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        var updateUserDto = new UpdateUserDto("Updated Name", UserType.AI, false);

        // Act
        var response = await Client.PutAsJsonAsync($"/api/Users/{user.Id}", updateUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Verify changes in database - reload from database to get fresh state
        Context.ChangeTracker.Clear();
        var updatedUser = await Context.Users.FindAsync(user.Id);
        Assert.NotNull(updatedUser);
        Assert.Equal("Updated Name", updatedUser.DisplayName);
        Assert.Equal(UserType.AI, updatedUser.Type);
        Assert.False(updatedUser.Active);
    }

    [Fact]
    public async Task UpdateUser_UpdatesOnlyProvidedFields()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Original Name", Type = UserType.Human, Active = true };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        var updateUserDto = new UpdateUserDto(DisplayName: "Updated Name");

        // Act
        var response = await Client.PutAsJsonAsync($"/api/Users/{user.Id}", updateUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Verify only DisplayName was updated - reload from database to get fresh state
        Context.ChangeTracker.Clear();
        var updatedUser = await Context.Users.FindAsync(user.Id);
        Assert.NotNull(updatedUser);
        Assert.Equal("Updated Name", updatedUser.DisplayName);
        Assert.Equal(UserType.Human, updatedUser.Type); // Unchanged
        Assert.True(updatedUser.Active); // Unchanged
    }

    [Fact]
    public async Task UpdateUser_ReturnsNotFound_WhenUserDoesNotExist()
    {
        // Arrange
        await SeedDatabase();
        var nonExistentId = Guid.NewGuid();
        var updateUserDto = new UpdateUserDto("Updated Name");

        // Act
        var response = await Client.PutAsJsonAsync($"/api/Users/{nonExistentId}", updateUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task UpdateUser_ReturnsNotFound_WhenUserIsArchived()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Archived User", Type = UserType.Human, Active = true };
        user.Archive();
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        var updateUserDto = new UpdateUserDto("Updated Name");

        // Act
        var response = await Client.PutAsJsonAsync($"/api/Users/{user.Id}", updateUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task DeleteUser_ReturnsNoContent_WhenUserExists()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "User to Delete", Type = UserType.Human, Active = true };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.DeleteAsync($"/api/Users/{user.Id}");

        // Assert
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Verify user is archived - reload from database to get fresh state
        Context.ChangeTracker.Clear();
        var archivedUser = await Context.Users.FindAsync(user.Id);
        Assert.NotNull(archivedUser);
        Assert.NotNull(archivedUser.ArchivedAt);
    }

    [Fact]
    public async Task DeleteUser_ReturnsNotFound_WhenUserDoesNotExist()
    {
        // Arrange
        await SeedDatabase();
        var nonExistentId = Guid.NewGuid();

        // Act
        var response = await Client.DeleteAsync($"/api/Users/{nonExistentId}");

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task DeleteUser_ReturnsNotFound_WhenUserIsAlreadyArchived()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "Already Archived", Type = UserType.Human, Active = true };
        user.Archive();
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.DeleteAsync($"/api/Users/{user.Id}");

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task GetArchivedUsers_ReturnsArchivedUsers()
    {
        // Arrange
        await SeedDatabase();

        var activeUser = new User { DisplayName = "Active User", Type = UserType.Human, Active = true };
        var archivedUser1 = new User { DisplayName = "Archived User 1", Type = UserType.Human, Active = true };
        var archivedUser2 = new User { DisplayName = "Archived User 2", Type = UserType.AI, Active = false };

        archivedUser1.Archive();
        archivedUser2.Archive();

        Context.Users.AddRange(activeUser, archivedUser1, archivedUser2);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.GetAsync("/api/Users/archived");

        // Assert
        response.EnsureSuccessStatusCode();
        var users = await response.Content.ReadFromJsonAsync<UserDto[]>(_jsonOptions);

        Assert.NotNull(users);
        Assert.Equal(2, users.Length);
        Assert.Contains(users, u => u.DisplayName == "Archived User 1");
        Assert.Contains(users, u => u.DisplayName == "Archived User 2");
        Assert.DoesNotContain(users, u => u.DisplayName == "Active User");
        Assert.All(users, u => Assert.NotNull(u.ArchivedAt));
    }

    [Fact]
    public async Task RestoreUser_ReturnsNoContent_WhenArchivedUserExists()
    {
        // Arrange
        await SeedDatabase();

        var user = new User { DisplayName = "User to Restore", Type = UserType.Human, Active = true };
        user.Archive();
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.PostAsync($"/api/Users/{user.Id}/restore", null);

        // Assert
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Verify user is restored - reload from database to get fresh state
        Context.ChangeTracker.Clear();
        var restoredUser = await Context.Users.FindAsync(user.Id);
        Assert.NotNull(restoredUser);
        Assert.Null(restoredUser.ArchivedAt);
    }

    [Fact]
    public async Task RestoreUser_ReturnsNotFound_WhenUserDoesNotExist()
    {
        // Arrange
        await SeedDatabase();
        var nonExistentId = Guid.NewGuid();

        // Act
        var response = await Client.PostAsync($"/api/Users/{nonExistentId}/restore", null);

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task RestoreUser_ReturnsNotFound_WhenUserIsNotArchived()
    {
        // Arrange
        await SeedDatabase();

        var activeUser = new User { DisplayName = "Active User", Type = UserType.Human, Active = true };
        Context.Users.Add(activeUser);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.PostAsync($"/api/Users/{activeUser.Id}/restore", null);

        // Assert
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task CreateUser_IncludesProfileFields_WhenProvided()
    {
        // Arrange
        await SeedDatabase();

        var createUserDto = new CreateUserDto(
            "Test User",
            UserType.Human,
            true,
            "User description",
            "John Doe",
            "john@example.com",
            "+1-555-1234",
            "123 Main St",
            "American",
            "Class A, Class B"
        );

        // Act
        var response = await Client.PostAsJsonAsync("/api/Users", createUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);

        var userDto = await response.Content.ReadFromJsonAsync<UserDto>(_jsonOptions);
        Assert.NotNull(userDto);
        Assert.Equal("Test User", userDto.DisplayName);
        Assert.Equal("John Doe", userDto.FullName);
        Assert.Equal("john@example.com", userDto.Email);
        Assert.Equal("+1-555-1234", userDto.Phone);
        Assert.Equal("123 Main St", userDto.MailingAddress);
        Assert.Equal("American", userDto.Nationalities);
        Assert.Equal("Class A, Class B", userDto.VehicleLicences);

        // Verify user exists in database with profile fields
        var dbUser = await Context.Users.FindAsync(userDto.Id);
        Assert.NotNull(dbUser);
        Assert.Equal("John Doe", dbUser.FullName);
        Assert.Equal("john@example.com", dbUser.Email);
        Assert.Equal("+1-555-1234", dbUser.Phone);
        Assert.Equal("123 Main St", dbUser.MailingAddress);
        Assert.Equal("American", dbUser.Nationalities);
        Assert.Equal("Class A, Class B", dbUser.VehicleLicences);
    }

    [Fact]
    public async Task UpdateUser_UpdatesProfileFields_WhenProvided()
    {
        // Arrange
        await SeedDatabase();

        var user = new User
        {
            DisplayName = "Original Name",
            Type = UserType.Human,
            Active = true,
            FullName = "Original Full Name",
            Email = "original@example.com"
        };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        var updateUserDto = new UpdateUserDto(
            FullName: "Updated Full Name",
            Email: "updated@example.com",
            Phone: "+1-555-5678",
            MailingAddress: "456 Oak Ave",
            Nationalities: "Canadian",
            VehicleLicences: "Class C"
        );

        // Act
        var response = await Client.PutAsJsonAsync($"/api/Users/{user.Id}", updateUserDto, _jsonOptions);

        // Assert
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Verify changes in database
        Context.ChangeTracker.Clear();
        var updatedUser = await Context.Users.FindAsync(user.Id);
        Assert.NotNull(updatedUser);
        Assert.Equal("Updated Full Name", updatedUser.FullName);
        Assert.Equal("updated@example.com", updatedUser.Email);
        Assert.Equal("+1-555-5678", updatedUser.Phone);
        Assert.Equal("456 Oak Ave", updatedUser.MailingAddress);
        Assert.Equal("Canadian", updatedUser.Nationalities);
        Assert.Equal("Class C", updatedUser.VehicleLicences);
    }

    [Fact]
    public async Task GetUser_ReturnsProfileFields_WhenSet()
    {
        // Arrange
        await SeedDatabase();

        var user = new User
        {
            DisplayName = "Test User",
            Type = UserType.Human,
            Active = true,
            FullName = "John Smith",
            Email = "john.smith@example.com",
            Phone = "+1-555-9999",
            MailingAddress = "789 Elm St",
            Nationalities = "British, American",
            VehicleLicences = "Class A"
        };
        Context.Users.Add(user);
        await Context.SaveChangesAsync();

        // Act
        var response = await Client.GetAsync($"/api/Users/{user.Id}");

        // Assert
        response.EnsureSuccessStatusCode();
        var userDto = await response.Content.ReadFromJsonAsync<UserDto>(_jsonOptions);

        Assert.NotNull(userDto);
        Assert.Equal("John Smith", userDto.FullName);
        Assert.Equal("john.smith@example.com", userDto.Email);
        Assert.Equal("+1-555-9999", userDto.Phone);
        Assert.Equal("789 Elm St", userDto.MailingAddress);
        Assert.Equal("British, American", userDto.Nationalities);
        Assert.Equal("Class A", userDto.VehicleLicences);
    }
}
