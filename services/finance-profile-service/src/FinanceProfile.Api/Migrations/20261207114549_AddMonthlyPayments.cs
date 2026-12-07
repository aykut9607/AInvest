using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace FinanceProfile.Api.Migrations
{
    /// <inheritdoc />
    public partial class AddMonthlyPayments : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<int>(
                name: "income_day",
                table: "financial_profiles",
                type: "integer",
                nullable: true);

            migrationBuilder.CreateTable(
                name: "monthly_payments",
                columns: table => new
                {
                    id = table.Column<Guid>(type: "uuid", nullable: false, defaultValueSql: "gen_random_uuid()"),
                    profile_id = table.Column<Guid>(type: "uuid", nullable: false),
                    category = table.Column<string>(type: "character varying(20)", maxLength: 20, nullable: false),
                    name = table.Column<string>(type: "character varying(60)", maxLength: 60, nullable: true),
                    amount = table.Column<decimal>(type: "numeric(18,2)", precision: 18, scale: 2, nullable: false),
                    due_day = table.Column<int>(type: "integer", nullable: true),
                    sort_order = table.Column<int>(type: "integer", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("monthly_payments_pkey", x => x.id);
                    table.CheckConstraint("monthly_payments_amount_check", "amount > 0");
                    table.CheckConstraint("monthly_payments_category_check", "category IN ('RENT', 'HOME', 'CAR', 'BILLS', 'CREDIT', 'OTHER')");
                    table.CheckConstraint("monthly_payments_due_day_check", "due_day BETWEEN 1 AND 31");
                    table.ForeignKey(
                        name: "monthly_payments_profile_id_fkey",
                        column: x => x.profile_id,
                        principalTable: "financial_profiles",
                        principalColumn: "id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.AddCheckConstraint(
                name: "financial_profiles_income_day_check",
                table: "financial_profiles",
                sql: "income_day BETWEEN 1 AND 31");

            migrationBuilder.CreateIndex(
                name: "ix_monthly_payments_profile_id",
                table: "monthly_payments",
                column: "profile_id");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "monthly_payments");

            migrationBuilder.DropCheckConstraint(
                name: "financial_profiles_income_day_check",
                table: "financial_profiles");

            migrationBuilder.DropColumn(
                name: "income_day",
                table: "financial_profiles");
        }
    }
}
