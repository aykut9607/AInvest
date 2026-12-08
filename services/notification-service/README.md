# Notification Service

Warns a user **before** a money problem happens:

- "Kira ödemen 2 gün sonra"
- "Aylık harcama limitini aştın"
- "Böyle giderse 10 Ocak'ta kredi taksitini ödeyemeyebilirsin"

Spring Boot 3.5, Java 21, port **8083**, PostgreSQL `notification_db` (Flyway). Behind the gateway at
`/api/notifications/{userId}/**` (the `sameUser` policy: the id in the URL must be the token's `sub`).

Every number and every sentence is produced by code (deterministic). Each warning carries its numbers in `facts`, so
the AI can retell a warning in its own words without inventing a number.

## How it works

```
Finance Profile ──(REST, 2 s / 5 s timeouts)──► FinanceSnapshot
                                                     │   + recorded spending, settings (notification_db)
                                                     ▼
                                    ForecastEngine: cash day by day, 3 months, PLAN and PACE
                                                     ▼
                                    AlertEngine: PAYMENT_DUE, SHORTFALL_RISK, MONTHLY_DEFICIT,
                                                 BUDGET_EXCEEDED / BUDGET_NEAR, LARGE_SPENDING, SETUP
                                                     ▼
                              inbox (notifications): new ones only, (user_id, dedupe_key) unique
                                                     ▼
                              ReminderPlanner → ReminderQueue (min-heap): next payment reminder moments
```

**When a user is evaluated:**

- on every request that reads alerts or adds spending;
- every morning at 08:00, Turkish time (`DailyAlertJob`), for every known user;
- when one of the user's payment reminder moments comes due (`ReminderScheduler`).

| Part | File |
|---|---|
| Forecast (pure Java, no Spring) | [`domain/forecast/ForecastEngine.java`](src/main/java/com/ainvest/notification/domain/forecast/ForecastEngine.java) |
| Warnings and their Turkish text | [`domain/alert/AlertEngine.java`](src/main/java/com/ainvest/notification/domain/alert/AlertEngine.java) |
| Evaluate → inbox → plan reminders | [`domain/service/AlertService.java`](src/main/java/com/ainvest/notification/domain/service/AlertService.java) |
| Reminder min-heap and planner | [`domain/reminder/`](src/main/java/com/ainvest/notification/domain/reminder/) |
| Jobs | [`scheduling/DailyAlertJob.java`](src/main/java/com/ainvest/notification/scheduling/DailyAlertJob.java), [`scheduling/ReminderScheduler.java`](src/main/java/com/ainvest/notification/scheduling/ReminderScheduler.java) |
| Schema | [`db/migration/V1__init.sql`](src/main/resources/db/migration/V1__init.sql) |

### The forecast

1. **Cash today.** Start from the cash the profile was saved with. Roll it forward to today:
   - add the salary on `incomeDay`;
   - subtract the dated payments that fell due;
   - subtract the spending recorded since then. Each day counts at least the plan's share for that day, so a user who
     records nothing is not treated as spending nothing.
2. **The next 3 months, day by day.**
   - The salary comes on its day.
   - Each dated payment (rent, bills, loan…) is paid on its due day. Day 31 falls on the last day of a short month.
   - The rest of the monthly outflow is spread over the days.
3. **Two scenarios.**
   - **PLAN:** the profile's planned spending.
   - **PACE:** the pace of the last 30 days, when that pace is above the plan ("böyle giderse").

   For each scenario, the first payment the cash cannot cover is `firstShortfall`.

### Payment reminders: the min-heap

A payment is reminded from `reminderDays` (0–7, default 3) before its due day.

- **Planning.** Every evaluation plans the user's next reminder moments: the day the reminder window opens, at
  `notification.reminders.time`. They go into one heap for all users, nearest first. The heap is a `PriorityQueue`,
  so adding a moment and taking the next one cost O(log n).
- **The tick.** Every 60 s a tick takes only the moments that are due and evaluates those users, once per user.
- **Replacing a user's plan.** When a user is evaluated again, their old moments are not searched out of the heap,
  which would cost O(n). They are skipped when they reach the top (lazy deletion by generation). The heap is rebuilt
  when skipped entries outnumber live ones.
- **On start.** The heap lives in memory. When the service starts, every known user is evaluated once: this
  rebuilds the heap and also delivers what was due while the service was down.
- **Finance down.** If Finance does not answer when a moment fires, the moment is tried again after 5 minutes,
  while its day lasts.

The daily job stays as the safety net for the warnings that have no date of their own: budget, deficit and
shortfall.

## Problem → solution → measurement

| Problem | Solution | Measurement |
|---|---|---|
| The same warning would land in the inbox every time the user opens the app or the daily job runs | Every warning has a `dedupe_key`; `(user_id, dedupe_key)` is unique and the inbox write is `INSERT … ON CONFLICT DO NOTHING` | `NotificationFlowTest` (real Postgres): after the first evaluation, a second `GET alerts` adds **0**, and the daily job adds **0** |
| "Can I pay next month?" A monthly average hides the day the money runs out | Cash day by day for 3 months, two scenarios (PLAN, PACE), first uncovered payment with the gap | Hand-calculated tests (`ForecastEngineTest`). Example: 20,000 cash, 12,000 spent today, 8,000 loan due on the 10th. The forecast gives **6,838.71** before the payment, so **1,161.29** is missing. Even the plan itself is short: 7,100 |
| Overspending looks fine this month and breaks the next | PACE runs the last 30 days' pace forward; the warning says the date and what the plan would change | `spendingAboveThePlan_runsShortInAboutAMonth…`: the plan is fine, PACE is short on 10 Jan by **451.61** |
| Payment reminders depended on a sweep of every user once a day: N Finance calls, even for users with nothing due. A missed 08:00 run (service down) is not repeated by Spring's cron | Min-heap of reminder moments, nearest first. The tick evaluates only users whose moment has come. Plans are replaced with lazy deletion. Rebuild on start | `ReminderQueueTest`: **100,000** reminders of 20,000 users planned in **~0.3 s** and taken out in time order in **~0.6 s**. After 10,000 re-plans of one user the heap holds **≤ 70** entries, not 20,000. `ReminderSchedulerTest`: two due payments of one user → **1** evaluation; users not due → **0** |
| Finance down or hanging | Finance client timeouts of 2 s (connect) and 5 s (read). A new spending is saved anyway (`alertsAvailable: false`). A reminder is retried every 5 min while its day lasts. One user's failure does not stop the daily job | `FinanceProfileClientTest`, `DailyAlertJobTest`, `ReminderSchedulerTest` |
| The AI and this service could tell the user two different dates for the same deficit | The cash timing has one owner. The AI reads `GET forecast` and repeats its date and severity | Same date and severity end to end (7 Dec) |

## API

All endpoints are under `/api/notifications/{userId}`. Errors are returned as `{ "message": "…" }`.

| Endpoint | Description |
|---|---|
| `GET alerts` | Current warnings (`type`, `severity`, `title`, `message`, `facts`). New ones also go to the inbox. Calling it again changes nothing |
| `GET forecast` | Cash forecast: PLAN and PACE, `firstShortfall` |
| `GET` / `POST spending`, `DELETE spending/{id}` | Variable spending. `POST` returns the warnings that spending created |
| `GET` / `PUT settings` | Monthly limit; days before a payment to remind (0–7) |
| `GET inbox?unreadOnly&limit`, `POST inbox/{id}/read`, `POST inbox/read-all` | Inbox |

Try it: [`requests.http`](src/main/resources/requests.http).

## Running

Finance Profile must be running first. Its `AddMonthlyPayments` migration must also be applied.

```powershell
cd services\notification-service
.\mvnw.cmd spring-boot:run          # Flyway creates the schema in notification_db
.\mvnw.cmd test                     # NotificationFlowTest needs the postgres container
```

Settings are in [`application.properties`](src/main/resources/application.properties):

| Setting | Default | What it controls |
|---|---|---|
| `notification.zone` | `Europe/Istanbul` | Time zone for due days and the daily job |
| `notification.horizon-months` | `3` | How far ahead the forecast runs |
| `notification.scheduler.*` | on, 08:00 | The daily job |
| `notification.reminders.*` | on, `00:00` | The reminder heap: time of day, 60 s tick, 5 min retry |
| `FINANCE_BASE_URL` | `http://localhost:5293` | Address of Finance Profile |
| `DB_PASSWORD` | — | Password for `notification_db` |
