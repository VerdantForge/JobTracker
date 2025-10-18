using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace JobTracker.Migrations
{
    /// <inheritdoc />
    public partial class AddOrganizationForeignKeys : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateIndex(
                name: "IX_JobPostings_OrganizationId",
                table: "JobPostings",
                column: "OrganizationId");

            migrationBuilder.AddForeignKey(
                name: "FK_JobApplications_Organizations_OrganizationId",
                table: "JobApplications",
                column: "OrganizationId",
                principalTable: "Organizations",
                principalColumn: "Id",
                onDelete: ReferentialAction.Restrict);

            migrationBuilder.AddForeignKey(
                name: "FK_JobPostings_Organizations_OrganizationId",
                table: "JobPostings",
                column: "OrganizationId",
                principalTable: "Organizations",
                principalColumn: "Id",
                onDelete: ReferentialAction.Restrict);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_JobApplications_Organizations_OrganizationId",
                table: "JobApplications");

            migrationBuilder.DropForeignKey(
                name: "FK_JobPostings_Organizations_OrganizationId",
                table: "JobPostings");

            migrationBuilder.DropIndex(
                name: "IX_JobPostings_OrganizationId",
                table: "JobPostings");
        }
    }
}
