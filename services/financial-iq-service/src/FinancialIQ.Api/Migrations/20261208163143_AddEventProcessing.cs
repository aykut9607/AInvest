using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace FinancialIQ.Api.Migrations
{
    /// <inheritdoc />
    public partial class AddEventProcessing : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // Faz 4: processed_events (idempotency), outbox_messages (transactional outbox) and financial_iq_ai_status
            // (AI saga state; its own table because any update of financial_iq_results would change row_version,
            // i.e. the resultVersion everyone compares, although the score did not change)
            migrationBuilder.CreateTable(
                name: "financial_iq_ai_status",
                columns: table => new
                {
                    user_id = table.Column<string>(type: "nvarchar(100)", maxLength: 100, nullable: false),
                    result_version = table.Column<long>(type: "bigint", nullable: false),
                    ai_status = table.Column<string>(type: "nvarchar(20)", maxLength: 20, nullable: false),
                    ai_explanation = table.Column<string>(type: "nvarchar(max)", nullable: true),
                    iq_event_id = table.Column<Guid>(type: "uniqueidentifier", nullable: true),
                    updated_at = table.Column<DateTime>(type: "datetime2(3)", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_financial_iq_ai_status", x => x.user_id);
                    table.CheckConstraint("CK_financial_iq_ai_status_ai_status", "[ai_status] IN (N'PENDING_AI', N'COMPLETE', N'INVALIDATED')");
                });

            migrationBuilder.CreateTable(
                name: "outbox_messages",
                columns: table => new
                {
                    id = table.Column<long>(type: "bigint", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    event_id = table.Column<Guid>(type: "uniqueidentifier", nullable: false),
                    event_type = table.Column<string>(type: "nvarchar(100)", maxLength: 100, nullable: false),
                    message_key = table.Column<string>(type: "nvarchar(100)", maxLength: 100, nullable: false),
                    payload = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    occurred_at = table.Column<DateTime>(type: "datetime2(3)", nullable: false),
                    published_at = table.Column<DateTime>(type: "datetime2(3)", nullable: true),
                    attempts = table.Column<int>(type: "int", nullable: false),
                    last_error = table.Column<string>(type: "nvarchar(1000)", maxLength: 1000, nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_outbox_messages", x => x.id);
                });

            migrationBuilder.CreateTable(
                name: "processed_events",
                columns: table => new
                {
                    event_id = table.Column<Guid>(type: "uniqueidentifier", nullable: false),
                    event_type = table.Column<string>(type: "nvarchar(100)", maxLength: 100, nullable: false),
                    processed_at = table.Column<DateTime>(type: "datetime2(3)", nullable: false, defaultValueSql: "SYSUTCDATETIME()")
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_processed_events", x => x.event_id);
                });

            migrationBuilder.CreateIndex(
                name: "IX_outbox_messages_unpublished",
                table: "outbox_messages",
                column: "id",
                filter: "[published_at] IS NULL");

            migrationBuilder.CreateIndex(
                name: "UX_outbox_messages_event_id",
                table: "outbox_messages",
                column: "event_id",
                unique: true);

            // /latest also returns the saga state, but only when it belongs to the current result version (a state
            // left from an earlier result is not shown). Old results have no row: both columns NULL
            migrationBuilder.Sql(GetLatestProcedure(withAiStatus: true));
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql(GetLatestProcedure(withAiStatus: false));

            migrationBuilder.DropTable(
                name: "financial_iq_ai_status");

            migrationBuilder.DropTable(
                name: "outbox_messages");

            migrationBuilder.DropTable(
                name: "processed_events");
        }

        // usp_GetLatestIqResult with or without the AI saga columns (without = the version from AddResultVersionToGetLatest)
        private static string GetLatestProcedure(bool withAiStatus)
        {
            var columns = withAiStatus
                ? @",
           s.ai_status                   AS AiStatus,
           s.ai_explanation              AS AiExplanation"
                : "";
            var join = withAiStatus
                ? @"
    LEFT JOIN dbo.financial_iq_ai_status AS s
           ON s.user_id = r.user_id
          AND s.result_version = CONVERT(bigint, r.row_version)"
                : "";

            return $@"
CREATE OR ALTER PROCEDURE dbo.usp_GetLatestIqResult
    @UserId nvarchar(100)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT r.id                          AS Id,
           r.user_id                     AS UserId,
           r.score                       AS Score,
           r.segment                     AS Segment,
           r.factor_breakdown            AS FactorBreakdown,
           r.created_at                  AS CreatedAt,
           r.updated_at                  AS UpdatedAt,
           CONVERT(bigint, r.row_version) AS ResultVersion{columns}
    FROM dbo.financial_iq_results AS r{join}
    WHERE r.user_id = @UserId;
END";
        }
    }
}
