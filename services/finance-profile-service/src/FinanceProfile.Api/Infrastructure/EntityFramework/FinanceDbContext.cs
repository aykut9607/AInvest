using Microsoft.EntityFrameworkCore;
using FinanceProfile.Api.Domain.Entities;

namespace FinanceProfile.Api.Infrastructure.EntityFramework;

public class FinanceDbContext : DbContext
{
    public FinanceDbContext(DbContextOptions<FinanceDbContext> options) : base(options) { }

    public DbSet<FinancialProfile> FinancialProfiles { get; set; }
    public DbSet<MonthlyPayment> MonthlyPayments { get; set; }
    public DbSet<OutboxMessage> OutboxMessages { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        // mapping mirrors the hand-made table in Database/finance_db_financial_profiles.sql
        // (same types, defaults and constraint names) so the InitialCreate migration is a true baseline
        modelBuilder.Entity<FinancialProfile>(entity =>
        {
            entity.ToTable("financial_profiles", t =>
            {
                t.HasCheckConstraint("financial_profiles_monthly_income_check", "monthly_income > 0");
                t.HasCheckConstraint("financial_profiles_monthly_expenses_check", "monthly_expenses >= 0");
                t.HasCheckConstraint("financial_profiles_monthly_debt_payment_check", "monthly_debt_payment >= 0");
                t.HasCheckConstraint("financial_profiles_total_debt_check", "total_debt >= 0");
                t.HasCheckConstraint("financial_profiles_cash_reserve_check", "cash_reserve >= 0");
                t.HasCheckConstraint("financial_profiles_investment_amount_check", "investment_amount >= 0");
                t.HasCheckConstraint("financial_profiles_risk_preference_check", "risk_preference IN ('LOW', 'MEDIUM', 'HIGH')");
                t.HasCheckConstraint("financial_profiles_impatience_level_check", "impatience_level BETWEEN 1 AND 5");
                // NULL passes an IN check, so unanswered questions stay allowed
                t.HasCheckConstraint("financial_profiles_bills_on_time_check", InList("bills_on_time", FinancialProfile.BillsOnTimeValues));
                t.HasCheckConstraint("financial_profiles_minimum_payment_months_check", InList("minimum_payment_months", FinancialProfile.MinimumPaymentMonthsValues));
                t.HasCheckConstraint("financial_profiles_late_payments_check", InList("late_payments", FinancialProfile.LatePaymentsValues));
                t.HasCheckConstraint("financial_profiles_income_day_check", "income_day BETWEEN 1 AND 31");
            });

            entity.HasKey(p => p.Id).HasName("financial_profiles_pkey");
            entity.HasIndex(p => p.UserId).IsUnique().HasDatabaseName("financial_profiles_user_id_key");

            entity.Property(p => p.Id).HasColumnName("id").HasDefaultValueSql("gen_random_uuid()");
            entity.Property(p => p.UserId).HasColumnName("user_id").HasMaxLength(FinancialProfile.UserIdMaxLength);
            entity.Property(p => p.MonthlyIncome).HasColumnName("monthly_income").HasPrecision(18, 2);
            entity.Property(p => p.MonthlyExpenses).HasColumnName("monthly_expenses").HasPrecision(18, 2);
            entity.Property(p => p.MonthlyDebtPayment).HasColumnName("monthly_debt_payment").HasPrecision(18, 2);
            entity.Property(p => p.TotalDebt).HasColumnName("total_debt").HasPrecision(18, 2);
            entity.Property(p => p.CashReserve).HasColumnName("cash_reserve").HasPrecision(18, 2);
            entity.Property(p => p.InvestmentAmount).HasColumnName("investment_amount").HasPrecision(18, 2);
            // nullable since scoring v2 (optional answer, see FinancialProfile.RiskPreference)
            entity.Property(p => p.RiskPreference).HasColumnName("risk_preference").HasMaxLength(20).IsRequired(false);
            // default 3 (neutral) also fills existing rows when the column is added
            entity.Property(p => p.ImpatienceLevel).HasColumnName("impatience_level").HasDefaultValue(3).HasSentinel(0);
            entity.Property(p => p.CreatedAt).HasColumnName("created_at").HasDefaultValueSql("now()");
            entity.Property(p => p.UpdatedAt).HasColumnName("updated_at").HasDefaultValueSql("now()");
            // payment discipline answers (optional, not a scoring input yet)
            entity.Property(p => p.BillsOnTime).HasColumnName("bills_on_time").HasMaxLength(FinancialProfile.PaymentAnswerMaxLength).IsRequired(false);
            entity.Property(p => p.MinimumPaymentMonths).HasColumnName("minimum_payment_months").HasMaxLength(FinancialProfile.PaymentAnswerMaxLength).IsRequired(false);
            entity.Property(p => p.LatePayments).HasColumnName("late_payments").HasMaxLength(FinancialProfile.PaymentAnswerMaxLength).IsRequired(false);
            // salary day (optional, used by the Notification Service's cash forecast)
            entity.Property(p => p.IncomeDay).HasColumnName("income_day").IsRequired(false);

            // a profile owns its payments: deleting the profile deletes them, and a payment dropped from the list
            // (an orphan) is deleted on save. Always loaded with the profile (small list, at most 30 rows)
            entity.HasMany(p => p.MonthlyPayments).WithOne().HasForeignKey(p => p.ProfileId)
                .OnDelete(DeleteBehavior.Cascade).HasConstraintName("monthly_payments_profile_id_fkey");
            entity.Navigation(p => p.MonthlyPayments).AutoInclude();
        });

        modelBuilder.Entity<MonthlyPayment>(entity =>
        {
            entity.ToTable("monthly_payments", t =>
            {
                t.HasCheckConstraint("monthly_payments_category_check", InList("category", MonthlyPayment.Categories));
                t.HasCheckConstraint("monthly_payments_amount_check", "amount > 0");
                t.HasCheckConstraint("monthly_payments_due_day_check", "due_day BETWEEN 1 AND 31");
            });
            entity.HasKey(p => p.Id).HasName("monthly_payments_pkey");
            entity.HasIndex(p => p.ProfileId).HasDatabaseName("ix_monthly_payments_profile_id");

            entity.Property(p => p.Id).HasColumnName("id").HasDefaultValueSql("gen_random_uuid()");
            entity.Property(p => p.ProfileId).HasColumnName("profile_id");
            entity.Property(p => p.Category).HasColumnName("category").HasMaxLength(MonthlyPayment.CategoryMaxLength);
            entity.Property(p => p.Name).HasColumnName("name").HasMaxLength(MonthlyPayment.NameMaxLength).IsRequired(false);
            entity.Property(p => p.Amount).HasColumnName("amount").HasPrecision(18, 2);
            entity.Property(p => p.DueDay).HasColumnName("due_day").IsRequired(false);
            entity.Property(p => p.SortOrder).HasColumnName("sort_order");
        });

        // transactional outbox (Faz 4): written with the profile change, published by OutboxPublisher
        modelBuilder.Entity<OutboxMessage>(entity =>
        {
            entity.ToTable("outbox_messages", t =>
                t.HasCheckConstraint("outbox_messages_attempts_check", "attempts >= 0"));
            entity.HasKey(m => m.Id).HasName("outbox_messages_pkey");
            entity.HasIndex(m => m.EventId).IsUnique().HasDatabaseName("outbox_messages_event_id_key");
            // the publisher's only query: the oldest rows that are neither published nor dead-lettered. The partial
            // index stays as small as the backlog (usually empty) however many published rows the table keeps
            entity.HasIndex(m => m.Id).HasDatabaseName("ix_outbox_messages_pending")
                .HasFilter("published_at IS NULL AND dead_lettered_at IS NULL");
            // calculate-iq asks for the user's latest profile event (X-Source-Event-Id): a seek, however long the table
            entity.HasIndex(m => new { m.AggregateKey, m.EventType, m.Id }).HasDatabaseName("ix_outbox_messages_user_event");

            entity.Property(m => m.Id).HasColumnName("id").UseIdentityAlwaysColumn();
            entity.Property(m => m.EventId).HasColumnName("event_id");
            entity.Property(m => m.EventType).HasColumnName("event_type").HasMaxLength(OutboxMessage.EventTypeMaxLength);
            entity.Property(m => m.AggregateKey).HasColumnName("aggregate_key").HasMaxLength(FinancialProfile.UserIdMaxLength);
            entity.Property(m => m.CorrelationId).HasColumnName("correlation_id").HasMaxLength(OutboxMessage.CorrelationIdMaxLength);
            entity.Property(m => m.Payload).HasColumnName("payload").HasColumnType("jsonb");
            entity.Property(m => m.OccurredAt).HasColumnName("occurred_at");
            entity.Property(m => m.PublishedAt).HasColumnName("published_at");
            entity.Property(m => m.Attempts).HasColumnName("attempts");
            entity.Property(m => m.NextAttemptAt).HasColumnName("next_attempt_at");
            entity.Property(m => m.LastError).HasColumnName("last_error").HasMaxLength(OutboxMessage.LastErrorMaxLength);
            entity.Property(m => m.DeadLetteredAt).HasColumnName("dead_lettered_at");
        });
    }

    //example lets say values are ["NONE", "ONCE"] -> "late_payments IN ('NONE', 'ONCE')"
    private static string InList(string column, IEnumerable<string> values)
        => $"{column} IN ({string.Join(", ", values.Select(v => $"'{v}'"))})";
}
