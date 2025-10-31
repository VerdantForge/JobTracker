using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;
using JobTracker.DTOs;

namespace JobTracker.Mappings;

public static class EntityMappingExtensions
{
    // User mappings
    public static UserDto ToDto(this User user)
    {
        return new UserDto(
            user.Id,
            user.DisplayName,
            user.Type,
            user.Active,
            user.UserDescription,
            user.FullName,
            user.Email,
            user.Phone,
            user.MailingAddress,
            user.Nationalities,
            user.VehicleLicences,
            user.CreatedAt,
            user.UpdatedAt,
            user.ArchivedAt
        );
    }

    public static User ToEntity(this CreateUserDto dto)
    {
        return new User
        {
            DisplayName = dto.DisplayName,
            Type = dto.Type,
            Active = dto.Active,
            UserDescription = dto.UserDescription,
            FullName = dto.FullName,
            Email = dto.Email,
            Phone = dto.Phone,
            MailingAddress = dto.MailingAddress,
            Nationalities = dto.Nationalities,
            VehicleLicences = dto.VehicleLicences
        };
    }

    // Company mappings
    public static CompanyDto ToDto(this Company company)
    {
        return new CompanyDto(
            company.Id,
            company.Name,
            company.Description,
            company.Location,
            company.EmployeeCount,
            company.ExternalIds.Select(e => e.ToDto()).ToList().AsReadOnly(),
            company.CreatedAt,
            company.UpdatedAt,
            company.ArchivedAt
        );
    }

    public static Company ToEntity(this CreateCompanyDto dto)
    {
        var company = new Company
        {
            Name = dto.Name,
            Description = dto.Description,
            Location = dto.Location,
            EmployeeCount = dto.EmployeeCount
        };

        if (dto.ExternalIds != null)
        {
            foreach (var externalIdDto in dto.ExternalIds)
            {
                company.AddExternalId(ExternalId.Create(externalIdDto.System, externalIdDto.Value));
            }
        }

        return company;
    }

    // JobPosting mappings
    public static JobPostingDto ToDto(this JobPosting jobPosting)
    {
        return new JobPostingDto(
            jobPosting.Id,
            jobPosting.OrganizationId,
            jobPosting.CompanyId,
            jobPosting.Title,
            jobPosting.Description,
            jobPosting.DescriptionLanguageCode,
            jobPosting.ApplicationLink,
            jobPosting.ApplicationType,
            jobPosting.Location,
            jobPosting.WorkloadFte,
            jobPosting.ContractType,
            jobPosting.SpokenLanguageRequirements.Select(l => l.ToDto()).ToList().AsReadOnly(),
            jobPosting.PublishedAt,
            jobPosting.SalaryRange?.ToDto(),
            jobPosting.ExternalIds.Select(e => e.ToDto()).ToList().AsReadOnly(),
            jobPosting.Company?.ToDto(),
            jobPosting.CreatedAt,
            jobPosting.UpdatedAt,
            jobPosting.ArchivedAt
        );
    }

    public static JobPosting ToEntity(this CreateJobPostingDto dto)
    {
        var jobPosting = new JobPosting
        {
            OrganizationId = dto.OrganizationId,
            CompanyId = dto.CompanyId ?? throw new ArgumentException("CompanyId is required"),
            Title = dto.Title,
            Description = dto.Description,
            DescriptionLanguageCode = dto.DescriptionLanguageCode,
            ApplicationLink = dto.ApplicationLink,
            ApplicationType = dto.ApplicationType,
            Location = dto.Location,
            WorkloadFte = dto.WorkloadFte,
            ContractType = dto.ContractType,
            PublishedAt = dto.PublishedAt
        };

        if (dto.SalaryRange != null)
        {
            jobPosting.SetSalaryRange(dto.SalaryRange.ToEntity());
        }

        if (dto.SpokenLanguageRequirements != null)
        {
            foreach (var langReq in dto.SpokenLanguageRequirements)
            {
                jobPosting.AddLanguageRequirement(langReq.ToEntity());
            }
        }

        if (dto.ExternalIds != null)
        {
            foreach (var externalIdDto in dto.ExternalIds)
            {
                jobPosting.AddExternalId(ExternalId.Create(externalIdDto.System, externalIdDto.Value));
            }
        }

        return jobPosting;
    }

    // ExternalId mappings
    public static ExternalIdDto ToDto(this ExternalId externalId)
    {
        return new ExternalIdDto(externalId.System, externalId.Value);
    }

    // SalaryRange mappings
    public static SalaryRangeDto ToDto(this SalaryRange salaryRange)
    {
        return new SalaryRangeDto(
            salaryRange.Min,
            salaryRange.Max,
            salaryRange.Currency,
            salaryRange.Period
        );
    }

    public static SalaryRange ToEntity(this SalaryRangeDto dto)
    {
        return SalaryRange.Create(dto.Min, dto.Max, dto.Currency, dto.Period);
    }

    public static SalaryRange ToEntity(this SetSalaryRangeDto dto)
    {
        return SalaryRange.Create(dto.Min, dto.Max, dto.Currency, dto.Period);
    }

    // LanguageRequirement mappings
    public static LanguageRequirementDto ToDto(this LanguageRequirement languageRequirement)
    {
        return new LanguageRequirementDto(
            languageRequirement.LanguageCode,
            languageRequirement.Level
        );
    }

    public static LanguageRequirement ToEntity(this LanguageRequirementDto dto)
    {
        return LanguageRequirement.Create(dto.LanguageCode, dto.Level);
    }

    public static LanguageRequirement ToEntity(this AddLanguageRequirementDto dto)
    {
        return LanguageRequirement.Create(dto.LanguageCode, dto.Level);
    }

    // JobApplication mappings
    public static JobApplicationDto ToDto(this JobApplication jobApplication)
    {
        return new JobApplicationDto(
            jobApplication.Id,
            jobApplication.OrganizationId,
            jobApplication.JobPostingId,
            jobApplication.ApplicantUserId,
            jobApplication.AssignedToUserId,
            jobApplication.Title,
            jobApplication.Status,
            jobApplication.StatusChangedAt,
            jobApplication.SubmittedAt,
            jobApplication.Notes,
            jobApplication.CoverLetter,
            jobApplication.ResumeId,
            jobApplication.ApplicationSource,
            jobApplication.ExpectedSalaryMin,
            jobApplication.ExpectedSalaryMax,
            jobApplication.SalaryCurrency,
            jobApplication.LastFollowUpAt,
            jobApplication.NextFollowUpAt,
            jobApplication.InterviewDate,
            jobApplication.InterviewNotes,
            jobApplication.InterviewType,
            jobApplication.ExternalIds.Select(e => e.ToDto()).ToList().AsReadOnly(),
            jobApplication.ApplicantUser?.ToDto(),
            jobApplication.AssignedToUser?.ToDto(),
            jobApplication.JobPosting?.ToDto(),
            jobApplication.Resume?.ToDto(),
            jobApplication.CreatedAt,
            jobApplication.UpdatedAt,
            jobApplication.ArchivedAt
        );
    }

    public static JobApplication ToEntity(this CreateJobApplicationDto dto)
    {
        var jobApplication = new JobApplication
        {
            OrganizationId = dto.OrganizationId,
            JobPostingId = dto.JobPostingId,
            ApplicantUserId = dto.ApplicantUserId,
            AssignedToUserId = dto.AssignedToUserId,
            Title = dto.Title,
            Status = dto.Status,
            Notes = dto.Notes,
            CoverLetter = dto.CoverLetter,
            ResumeId = dto.ResumeId,
            ApplicationSource = dto.ApplicationSource,
            ExpectedSalaryMin = dto.ExpectedSalaryMin,
            ExpectedSalaryMax = dto.ExpectedSalaryMax,
            SalaryCurrency = dto.SalaryCurrency,
            NextFollowUpAt = dto.NextFollowUpAt,
            InterviewDate = dto.InterviewDate,
            InterviewNotes = dto.InterviewNotes,
            InterviewType = dto.InterviewType
        };

        if (dto.ExternalIds != null)
        {
            foreach (var externalIdDto in dto.ExternalIds)
            {
                jobApplication.AddExternalId(ExternalId.Create(externalIdDto.System, externalIdDto.Value));
            }
        }

        return jobApplication;
    }

    // InterviewContext mappings
    public static InterviewContextDto ToDto(this InterviewContext context)
    {
        return new InterviewContextDto(
            context.Id,
            context.OrganizationId,
            context.JobPostingId,
            context.CompanyId,
            context.JobApplicationId,
            context.InterviewType,
            context.Notes,
            context.JobPosting?.ToDto(),
            context.Company?.ToDto(),
            context.JobApplication?.ToDto(),
            context.Questions.Select(q => q.ToDto()).ToList().AsReadOnly(),
            context.CreatedAt,
            context.UpdatedAt,
            context.ArchivedAt
        );
    }

    public static InterviewContext ToEntity(this CreateInterviewContextDto dto)
    {
        return new InterviewContext
        {
            OrganizationId = dto.OrganizationId,
            JobPostingId = dto.JobPostingId,
            CompanyId = dto.CompanyId,
            JobApplicationId = dto.JobApplicationId,
            InterviewType = dto.InterviewType,
            Notes = dto.Notes
        };
    }

    // InterviewQuestion mappings
    public static InterviewQuestionDto ToDto(this InterviewQuestion question)
    {
        return new InterviewQuestionDto(
            question.Id,
            question.InterviewContextId,
            question.Question,
            question.Answer,
            question.GeneratedBy,
            question.ConfidenceScore,
            question.Notes,
            question.CreatedAt,
            question.UpdatedAt,
            question.ArchivedAt
        );
    }

    public static InterviewQuestion ToEntity(this CreateInterviewQuestionDto dto)
    {
        return new InterviewQuestion
        {
            InterviewContextId = dto.InterviewContextId,
            Question = dto.Question,
            Answer = dto.Answer,
            GeneratedBy = dto.GeneratedBy,
            ConfidenceScore = dto.ConfidenceScore,
            Notes = dto.Notes
        };
    }

    // Organization mappings
    public static OrganizationDto ToDto(this Organization organization)
    {
        return new OrganizationDto
        {
            Id = organization.Id,
            Name = organization.Name,
            CreatedAt = organization.CreatedAt,
            ArchivedAt = organization.ArchivedAt
        };
    }

    public static Organization ToEntity(this CreateOrganizationDto dto)
    {
        return new Organization
        {
            Name = dto.Name
        };
    }

    // UserOrganization mappings
    public static UserOrganizationDto ToDto(this UserOrganization userOrganization)
    {
        return new UserOrganizationDto
        {
            UserId = userOrganization.UserId,
            OrganizationId = userOrganization.OrganizationId,
            Role = userOrganization.Role,
            JoinedAt = userOrganization.JoinedAt,
            ArchivedAt = userOrganization.ArchivedAt,
            IsActive = userOrganization.IsActive
        };
    }

    public static UserOrganizationDetailDto ToDetailDto(this UserOrganization userOrganization)
    {
        return new UserOrganizationDetailDto
        {
            UserId = userOrganization.UserId,
            UserDisplayName = userOrganization.User?.DisplayName ?? string.Empty,
            UserType = userOrganization.User?.Type ?? UserType.Human,
            OrganizationId = userOrganization.OrganizationId,
            OrganizationName = userOrganization.Organization?.Name ?? string.Empty,
            Role = userOrganization.Role,
            JoinedAt = userOrganization.JoinedAt,
            ArchivedAt = userOrganization.ArchivedAt,
            IsActive = userOrganization.IsActive
        };
    }

    public static UserOrganization ToEntity(this CreateUserOrganizationDto dto)
    {
        return new UserOrganization
        {
            UserId = dto.UserId,
            OrganizationId = dto.OrganizationId,
            Role = dto.Role
        };
    }

    // Resume mappings
    public static ResumeDto ToDto(this Resume resume)
    {
        return new ResumeDto
        {
            Id = resume.Id,
            UserId = resume.UserId,
            OrganizationId = resume.OrganizationId,
            FileName = resume.FileName,
            ContentType = resume.ContentType,
            FileSizeBytes = resume.FileSizeBytes,
            IsDefault = resume.IsDefault,
            CreatedAt = resume.CreatedAt,
            UpdatedAt = resume.UpdatedAt
        };
    }
}
