using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace JobTracker.Migrations
{
    /// <inheritdoc />
    public partial class ConsolidateUserProfileToDescription : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // Step 1: Add new UserDescription column
            migrationBuilder.AddColumn<string>(
                name: "UserDescription",
                table: "Users",
                type: "text",
                nullable: true);

            // Step 2: Migrate existing data to YAML format
            migrationBuilder.Sql(@"
                UPDATE ""Users""
                SET ""UserDescription"" = 
                    CASE 
                        WHEN ""ProfileValues"" IS NOT NULL OR 
                             ""ProfileSkillsAndStrengths"" IS NOT NULL OR 
                             ""ProfileIndustriesAndRoles"" IS NOT NULL OR 
                             ""ProfileCareerAmbitions"" IS NOT NULL
                        THEN 
                            CONCAT(
                                CASE WHEN ""ProfileValues"" IS NOT NULL AND ""ProfileValues"" != '' 
                                    THEN 'values: |' || E'\n  ' || REPLACE(""ProfileValues"", E'\n', E'\n  ') || E'\n\n'
                                    ELSE '' 
                                END,
                                CASE WHEN ""ProfileSkillsAndStrengths"" IS NOT NULL AND ""ProfileSkillsAndStrengths"" != '' 
                                    THEN 'skills_and_strengths: |' || E'\n  ' || REPLACE(""ProfileSkillsAndStrengths"", E'\n', E'\n  ') || E'\n\n'
                                    ELSE '' 
                                END,
                                CASE WHEN ""ProfileIndustriesAndRoles"" IS NOT NULL AND ""ProfileIndustriesAndRoles"" != '' 
                                    THEN 'industries_and_roles: |' || E'\n  ' || REPLACE(""ProfileIndustriesAndRoles"", E'\n', E'\n  ') || E'\n\n'
                                    ELSE '' 
                                END,
                                CASE WHEN ""ProfileCareerAmbitions"" IS NOT NULL AND ""ProfileCareerAmbitions"" != '' 
                                    THEN 'career_ambitions: |' || E'\n  ' || REPLACE(""ProfileCareerAmbitions"", E'\n', E'\n  ')
                                    ELSE '' 
                                END
                            )
                        ELSE NULL
                    END
                WHERE ""ProfileValues"" IS NOT NULL OR 
                      ""ProfileSkillsAndStrengths"" IS NOT NULL OR 
                      ""ProfileIndustriesAndRoles"" IS NOT NULL OR 
                      ""ProfileCareerAmbitions"" IS NOT NULL;
            ");

            // Step 3: Drop old columns
            migrationBuilder.DropColumn(
                name: "ProfileValues",
                table: "Users");

            migrationBuilder.DropColumn(
                name: "ProfileSkillsAndStrengths",
                table: "Users");

            migrationBuilder.DropColumn(
                name: "ProfileIndustriesAndRoles",
                table: "Users");

            migrationBuilder.DropColumn(
                name: "ProfileCareerAmbitions",
                table: "Users");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Step 1: Add back old columns
            migrationBuilder.AddColumn<string>(
                name: "ProfileValues",
                table: "Users",
                type: "text",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "ProfileSkillsAndStrengths",
                table: "Users",
                type: "text",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "ProfileIndustriesAndRoles",
                table: "Users",
                type: "text",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "ProfileCareerAmbitions",
                table: "Users",
                type: "text",
                nullable: true);

            // Step 2: Attempt to parse YAML back to separate fields (basic implementation)
            // Note: This is a best-effort rollback and may not perfectly restore original formatting
            migrationBuilder.Sql(@"
                UPDATE ""Users""
                SET 
                    ""ProfileValues"" = NULLIF(TRIM(REGEXP_REPLACE(
                        SUBSTRING(""UserDescription"" FROM 'values: \|\n  (.+?)(\n\n|$)'), 
                        E'\n  ', E'\n', 'g'
                    )), ''),
                    ""ProfileSkillsAndStrengths"" = NULLIF(TRIM(REGEXP_REPLACE(
                        SUBSTRING(""UserDescription"" FROM 'skills_and_strengths: \|\n  (.+?)(\n\n|$)'), 
                        E'\n  ', E'\n', 'g'
                    )), ''),
                    ""ProfileIndustriesAndRoles"" = NULLIF(TRIM(REGEXP_REPLACE(
                        SUBSTRING(""UserDescription"" FROM 'industries_and_roles: \|\n  (.+?)(\n\n|$)'), 
                        E'\n  ', E'\n', 'g'
                    )), ''),
                    ""ProfileCareerAmbitions"" = NULLIF(TRIM(REGEXP_REPLACE(
                        SUBSTRING(""UserDescription"" FROM 'career_ambitions: \|\n  (.+?)$'), 
                        E'\n  ', E'\n', 'g'
                    )), '')
                WHERE ""UserDescription"" IS NOT NULL;
            ");

            // Step 3: Drop UserDescription column
            migrationBuilder.DropColumn(
                name: "UserDescription",
                table: "Users");
        }
    }
}
