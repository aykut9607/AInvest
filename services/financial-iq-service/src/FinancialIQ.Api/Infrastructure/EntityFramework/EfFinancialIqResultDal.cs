using System.Data;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Infrastructure.Abstract;
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;

namespace FinancialIQ.Api.Infrastructure.EntityFramework;

public class EfFinancialIqResultDal : EfEntityRepositoryBase<FinancialIqResult, FinancialIqDbContext>, IFinancialIqResultDal
{
    public EfFinancialIqResultDal(FinancialIqDbContext context) : base(context)
    {
    }

    // one call to usp_SaveIqResult: the database decides insert or update (MERGE) and writes the history row
    // in the same transaction. Values travel as typed parameters, never as SQL text, so no SQL injection.
    public Task SaveAsync(FinancialIqResult entity) => ExecuteSaveProcedureAsync(_context, entity);

    // shared with EfIqEventDal, which runs the same procedure inside its own transaction (outbox, processed events)
    internal static async Task ExecuteSaveProcedureAsync(FinancialIqDbContext context, FinancialIqResult entity)
    {
        var parameters = new[]
        {
            new SqlParameter("@UserId", SqlDbType.NVarChar, FinancialIqResult.UserIdMaxLength) { Value = entity.UserId },
            new SqlParameter("@Score", SqlDbType.Int) { Value = entity.Score },
            new SqlParameter("@Segment", SqlDbType.NVarChar, FinancialIqResult.SegmentMaxLength) { Value = entity.Segment },
            // size -1 = nvarchar(max)
            new SqlParameter("@FactorBreakdown", SqlDbType.NVarChar, -1) { Value = entity.FactorBreakdown },
            // must exist in scoring_rule_versions (foreign key), otherwise the procedure fails and nothing is saved
            new SqlParameter("@ScoringVersion", SqlDbType.NVarChar, ScoringRuleVersion.VersionMaxLength) { Value = entity.ScoringVersion }
        };

        await context.Database.ExecuteSqlRawAsync(
            "EXEC dbo.usp_SaveIqResult @UserId, @Score, @Segment, @FactorBreakdown, @ScoringVersion",
            parameters);
    }
}
