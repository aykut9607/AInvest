package com.ainvest.notification.domain.alert;

import com.ainvest.notification.domain.forecast.CashEvent;
import com.ainvest.notification.domain.forecast.FinanceSnapshot;
import com.ainvest.notification.domain.forecast.Forecast;
import com.ainvest.notification.domain.forecast.ScheduledPayment;
import com.ainvest.notification.domain.forecast.Scenario;
import com.ainvest.notification.domain.forecast.Shortfall;
import com.ainvest.notification.domain.forecast.Spending;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.time.YearMonth;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import static com.ainvest.notification.domain.alert.TurkishText.date;
import static com.ainvest.notification.domain.alert.TurkishText.money;
import static com.ainvest.notification.domain.alert.TurkishText.when;

/**
 * Turns a forecast into warnings. Pure and deterministic, like ForecastEngine. The goal is to warn early: a payment
 * that is coming, a month whose spending passed the limit, one big spending, and above all a payment that the cash
 * will not cover in the coming months if things go on like this.
 */
public class AlertEngine {

    // spending at or above this share of the limit gets a "limitine yaklaştın" note
    static final BigDecimal NEAR_LIMIT = new BigDecimal("0.80");
    // a spending of a quarter of the monthly limit (or a tenth of the income without a limit) is "big"
    static final BigDecimal LARGE_SHARE_OF_LIMIT = new BigDecimal("0.25");
    static final BigDecimal LARGE_SHARE_OF_INCOME = new BigDecimal("0.10");
    // a big spending is pointed out for this many days (today and the 2 days before)
    static final int LARGE_SPENDING_DAYS = 3;
    // a shortfall this close is CRITICAL
    static final int CRITICAL_WITHIN_DAYS = 31;

    // settings: monthlyLimit null = use the profile's planned spread-out spending; reminderDays 0-7
    public record Settings(BigDecimal monthlyLimit, int reminderDays) {
    }

    public List<Alert> alerts(FinanceSnapshot profile, Forecast forecast, List<Spending> spendings, Settings settings) {
        LocalDate today = forecast.today();
        List<Alert> alerts = new ArrayList<>();

        paymentsDue(profile, forecast, settings.reminderDays(), alerts);
        shortfall(forecast, alerts);
        deficit(forecast, alerts);

        BigDecimal limit = effectiveLimit(forecast, settings);
        budget(forecast, spendings, limit, settings.monthlyLimit() != null, alerts);
        largeSpending(forecast, spendings, limit, alerts);
        setup(profile, today, alerts);

        alerts.sort(Comparator.comparing(Alert::severity)
                .thenComparing(a -> a.eventDate() == null ? today : a.eventDate()));
        return List.copyOf(alerts);
    }

    // the limit the user set, otherwise the profile's planned spread-out spending (null = no budget warnings)
    public static BigDecimal effectiveLimit(Forecast forecast, Settings settings) {
        if (settings.monthlyLimit() != null) {
            return settings.monthlyLimit();
        }
        return forecast.plannedVariableMonthly().signum() > 0 ? forecast.plannedVariableMonthly() : null;
    }

    private void paymentsDue(FinanceSnapshot profile, Forecast forecast, int reminderDays, List<Alert> alerts) {
        LocalDate today = forecast.today();
        // due today: already counted in today's cash, so the balance before it is today's cash plus the payment
        for (ScheduledPayment payment : profile.datedPayments()) {
            if (today.getDayOfMonth() == Math.min(payment.dueDay(), today.lengthOfMonth())) {
                alerts.add(paymentDue(today, today, payment.label(), payment.category(), payment.amount(),
                        forecast.cashNow().add(payment.amount())));
            }
        }
        // the coming days: the balance before the payment in the PACE scenario (the more careful one)
        LocalDate last = today.plusDays(reminderDays);
        for (CashEvent event : forecast.pace().events()) {
            if (event.kind() == CashEvent.Kind.PAYMENT && !event.date().isAfter(last)) {
                alerts.add(paymentDue(today, event.date(), event.label(), event.category(), event.amount(), event.balanceBefore()));
            }
        }
    }

    private Alert paymentDue(LocalDate today, LocalDate due, String label, String category, BigDecimal amount, BigDecimal before) {
        long days = ChronoUnit.DAYS.between(today, due);
        String whenText = days == 0 ? "Bugün" : days == 1 ? "Yarın" : days + " gün sonra (" + date(due, today) + ")";
        boolean covered = before.compareTo(amount) >= 0;
        BigDecimal missing = amount.subtract(before.max(BigDecimal.ZERO));

        String message = whenText + " " + label + " ödemen var: " + money(amount) + ".";
        if (!covered) {
            message += " Bu tempoyla o gün tahmini nakdin " + money(before) + " olacak; " + money(missing) + " eksik kalıyor.";
        }
        Map<String, Object> facts = facts(
                "label", label, "category", category, "dueDate", due.toString(), "daysLeft", days,
                "amount", amount, "estimatedBalanceBefore", scale(before), "covered", covered,
                "missing", covered ? BigDecimal.ZERO.setScale(2) : scale(missing));
        String title = (days == 0 ? "Bugün ödeme günü: " : "Yaklaşan ödeme: ") + label;
        return new Alert(AlertType.PAYMENT_DUE, covered ? Severity.INFO : Severity.WARNING, title, message, due,
                "PAYMENT_DUE:" + nz(category) + ":" + label + ":" + due, facts);
    }

    private void shortfall(Forecast forecast, List<Alert> alerts) {
        Scenario pace = forecast.pace();
        Scenario plan = forecast.plan();
        if (!pace.hasShortfall()) {
            return;
        }
        LocalDate today = forecast.today();
        Shortfall s = pace.firstShortfall();
        boolean overspending = forecast.overspending();

        StringBuilder message = new StringBuilder();
        if (overspending) {
            message.append("Son 30 günde ").append(money(forecast.spendingLast30Days()))
                    .append(" harcadın; planın ayda ").append(money(forecast.plannedVariableMonthly())).append(". Böyle devam edersen ");
        } else {
            message.append("Planladığın ödeme ve harcamalarla ");
        }
        message.append(when(s.date(), today)).append(" (").append(date(s.date(), today)).append(") ");
        if (s.kind() == Shortfall.Kind.PAYMENT) {
            message.append(s.label()).append(" ödemesini (").append(money(s.amount())).append(") karşılayamayabilirsin; ")
                    .append(money(s.missing())).append(" eksik kalıyor.");
        } else {
            message.append("nakdin tükenebilir.");
        }
        message.append(" Şu an tahmini nakdin ").append(money(forecast.cashNow()))
                .append(", aylık gelirin ").append(money(forecast.monthlyIncome())).append(".");
        if (overspending) {
            if (!plan.hasShortfall()) {
                message.append(" Harcamalarını planladığın seviyeye (ayda ").append(money(forecast.plannedVariableMonthly()))
                        .append(") indirirsen bu açık oluşmuyor.");
            } else if (plan.firstShortfall().date().isAfter(s.date())) {
                message.append(" Planladığın seviyeye inersen açık ").append(date(plan.firstShortfall().date(), today))
                        .append(" tarihine kadar erteleniyor.");
            }
        }

        long days = ChronoUnit.DAYS.between(today, s.date());
        String title = s.kind() == Shortfall.Kind.PAYMENT
                // the label goes after the colon, like "Yaklaşan ödeme: Kira", so a name never sits capitalised mid-sentence
                ? (overspending ? "Bu tempoyla ödeme riskte: " : "Planınla ödeme riskte: ") + s.label()
                : (overspending ? "Bu tempoyla " : "Planınla ") + "nakdin tükeniyor";
        Map<String, Object> facts = facts(
                "kind", s.kind().name(), "label", s.label(), "category", s.category(), "date", s.date().toString(),
                "daysLeft", days, "amount", s.amount(), "balanceBefore", s.balanceBefore(), "missing", s.missing(),
                "cashNow", forecast.cashNow(), "monthlyIncome", forecast.monthlyIncome(),
                "spendingLast30Days", forecast.spendingLast30Days(), "plannedMonthlySpending", forecast.plannedVariableMonthly(),
                "overspending", overspending, "planAlsoShort", plan.hasShortfall(),
                "planShortfallDate", plan.hasShortfall() ? plan.firstShortfall().date().toString() : null);
        alerts.add(new Alert(AlertType.SHORTFALL_RISK, days <= CRITICAL_WITHIN_DAYS ? Severity.CRITICAL : Severity.WARNING,
                title, message.toString(), s.date(),
                // one warning per month and payment: the exact day moves a little as new spending comes in
                "SHORTFALL_RISK:" + YearMonth.from(s.date()) + ":" + s.label() + ":" + (overspending ? "PACE" : "PLAN"), facts));
    }

    private void deficit(Forecast forecast, List<Alert> alerts) {
        BigDecimal outflow = forecast.monthlyOutflow();
        BigDecimal gap = outflow.subtract(forecast.monthlyIncome());
        if (gap.signum() <= 0) {
            return;
        }
        String message = "Aylık ödeme ve harcama planın " + money(outflow) + ", aylık gelirin " + money(forecast.monthlyIncome())
                + ". Her ay yaklaşık " + money(gap) + " açık veriyorsun; bu açık nakdinden karşılanıyor.";
        alerts.add(new Alert(AlertType.MONTHLY_DEFICIT, Severity.WARNING, "Aylık ödemelerin gelirini aşıyor", message, null,
                "MONTHLY_DEFICIT:" + YearMonth.from(forecast.today()),
                facts("monthlyOutflow", outflow, "monthlyIncome", forecast.monthlyIncome(), "monthlyGap", scale(gap))));
    }

    private void budget(Forecast forecast, List<Spending> spendings, BigDecimal limit, boolean limitFromSettings, List<Alert> alerts) {
        if (limit == null) {
            return;
        }
        LocalDate today = forecast.today();
        YearMonth month = YearMonth.from(today);
        BigDecimal spent = spendings.stream()
                .filter(s -> YearMonth.from(s.date()).equals(month) && !s.date().isAfter(today))
                .map(Spending::amount).reduce(BigDecimal.ZERO, BigDecimal::add);
        int daysLeft = today.lengthOfMonth() - today.getDayOfMonth();
        String rest = daysLeft == 0 ? "ayın son günündesin." : "ayın bitmesine " + daysLeft + " gün var.";
        Map<String, Object> facts = facts("monthSpent", scale(spent), "monthlyLimit", scale(limit),
                "limitSource", limitFromSettings ? "SETTINGS" : "PROFILE", "daysLeftInMonth", daysLeft, "month", month.toString());

        if (spent.compareTo(limit) > 0) {
            String message = "Bu ay " + money(spent) + " harcadın; aylık harcama limitin " + money(limit) + ". Limitin "
                    + money(spent.subtract(limit)) + " üstündesin ve " + rest;
            alerts.add(new Alert(AlertType.BUDGET_EXCEEDED, Severity.WARNING, "Aylık harcama limitini aştın", message, null,
                    "BUDGET_EXCEEDED:" + month, facts));
        } else if (limit.signum() > 0 && spent.compareTo(limit.multiply(NEAR_LIMIT)) >= 0) {
            String message = "Bu ay " + money(spent) + " harcadın; aylık harcama limitin " + money(limit) + ". Limite "
                    + money(limit.subtract(spent)) + " kaldı ve " + rest;
            alerts.add(new Alert(AlertType.BUDGET_NEAR, Severity.INFO, "Harcama limitine yaklaştın", message, null,
                    "BUDGET_NEAR:" + month, facts));
        }
    }

    private void largeSpending(Forecast forecast, List<Spending> spendings, BigDecimal limit, List<Alert> alerts) {
        LocalDate today = forecast.today();
        boolean byLimit = limit != null && limit.signum() > 0;
        BigDecimal base = byLimit ? limit : forecast.monthlyIncome();
        if (base.signum() <= 0) {
            return;
        }
        BigDecimal threshold = base.multiply(byLimit ? LARGE_SHARE_OF_LIMIT : LARGE_SHARE_OF_INCOME);
        boolean risky = forecast.pace().hasShortfall();

        for (Spending s : spendings) {
            boolean recent = !s.date().isAfter(today) && s.date().isAfter(today.minusDays(LARGE_SPENDING_DAYS));
            if (!recent || s.amount().compareTo(threshold) < 0) {
                continue;
            }
            String day = s.date().equals(today) ? "Bugün" : date(s.date(), today) + " günü";
            String relation;
            if (!byLimit) {
                relation = "aylık gelirinin (" + money(base) + ") onda birinden fazla";
            } else if (s.amount().compareTo(base) >= 0) {
                relation = "aylık harcama limitinden (" + money(base) + ") bile fazla";
            } else if (s.amount().multiply(BigDecimal.TWO).compareTo(base) >= 0) {
                relation = "aylık harcama limitinin (" + money(base) + ") yarısından fazla";
            } else {
                relation = "aylık harcama limitinin (" + money(base) + ") dörtte birinden fazla";
            }
            String message = day + " " + money(s.amount()) + " tutarında bir harcama kaydettin. Bu tek harcama " + relation
                    + ". Tahmini nakdin şimdi " + money(forecast.cashNow()) + "."
                    + (risky ? " Bu tempoyla ödemelerinden biri risk altına giriyor." : "");
            alerts.add(new Alert(AlertType.LARGE_SPENDING, risky ? Severity.WARNING : Severity.INFO, "Büyük bir harcama yaptın",
                    message, s.date(), "LARGE_SPENDING:" + s.id(),
                    facts("spendingId", s.id(), "date", s.date().toString(), "amount", scale(s.amount()), "note", s.note(),
                            "comparedWith", byLimit ? "MONTHLY_LIMIT" : "MONTHLY_INCOME", "base", scale(base),
                            "cashNow", forecast.cashNow(), "paymentAtRisk", risky)));
        }
    }

    private void setup(FinanceSnapshot profile, LocalDate today, List<Alert> alerts) {
        boolean noDueDays = profile.datedPayments().isEmpty();
        boolean noIncomeDay = profile.incomeDay() == null;
        if (!noDueDays && !noIncomeDay) {
            return;
        }
        String missing = noDueDays && noIncomeDay ? "ödemelerinin günlerini ve maaş gününü"
                : noDueDays ? "kira, fatura ve taksitlerinin ödeme günlerini" : "maaş gününü";
        String message = "Profiline " + missing + " eklersen ödemelerinden önce hatırlatırız ve nakdinin yetip "
                + "yetmeyeceğini daha doğru söyleriz.";
        alerts.add(new Alert(AlertType.SETUP, Severity.INFO, "Uyarıları netleştir", message, null,
                "SETUP:" + (noDueDays && noIncomeDay ? "DUE_DAYS+INCOME_DAY" : noDueDays ? "DUE_DAYS" : "INCOME_DAY"),
                facts("missingDueDays", noDueDays, "missingIncomeDay", noIncomeDay)));
    }

    // an insertion-ordered map (null values allowed, unlike Map.of): the facts read in the order they were written
    private static Map<String, Object> facts(Object... keyValues) {
        Map<String, Object> map = new LinkedHashMap<>();
        for (int i = 0; i < keyValues.length; i += 2) {
            map.put((String) keyValues[i], keyValues[i + 1]);
        }
        return map;
    }

    private static BigDecimal scale(BigDecimal value) {
        return value.setScale(2, RoundingMode.HALF_UP);
    }

    private static String nz(String value) {
        return value == null ? "" : value;
    }
}
