import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";
import { getDebtPayoff, type DebtPayoff } from "../../api/panelApi";
import { useLanguage } from "../../i18n";
import { panelStrings, type PanelStrings } from "../../i18n/panel";
import { colors, spacing } from "../../theme";
import Card from "../Card";
import Field from "../Field";
import PrimaryButton from "../PrimaryButton";
import TextButton from "../TextButton";
import { ErrorRow, LoadingRow, Subtitle, loadErrorText, useLoad } from "./common";
import LineChart, { labelIndices, zeroBasedTicks } from "./LineChart";

const DEFAULT_INTEREST_PERCENT = 3.5;

type PercentParse = { ok: true; value: number } | { ok: false; error: "invalid" | "range" };

// the monthly interest field: "3,5", "3.5", "%3,5", "0" ... in percent, 0-100, at most 4 decimals
export function parsePercentInput(text: string): PercentParse {
  const trimmed = text.trim().replace(/^%/, "").replace(/%$/, "").trim();
  if (!/^\d{1,3}([.,]\d{1,4})?$/.test(trimmed)) return { ok: false, error: "invalid" };
  const value = Number(trimmed.replace(",", "."));
  if (!(value >= 0 && value <= 100)) return { ok: false, error: "range" };
  return { ok: true, value };
}

// 3.5 (%) -> 0.035 without floating noise in the query string
const percentToRate = (percent: number) => Number((percent / 100).toFixed(6));

interface Props {
  userId: string;
  reloadKey: string;
  onEditProfile: () => void;
}

// GET /api/Profiles/{userId}/debt-payoff with the saved debt and installment and a monthly interest the user picks
export default function DebtPayoffCard({ userId, reloadKey, onEditProfile }: Props) {
  const { t, lang } = useLanguage();
  const p = panelStrings[lang];
  const [rateText, setRateText] = useState(() => p.formatDecimal(DEFAULT_INTEREST_PERCENT, 4));
  const [ratePercent, setRatePercent] = useState(DEFAULT_INTEREST_PERCENT);
  const [rateError, setRateError] = useState<"invalid" | "range" | null>(null);
  const payoff = useLoad(() => getDebtPayoff(userId, percentToRate(ratePercent)), `${userId}|${reloadKey}|${ratePercent}`);

  const recalculate = () => {
    const parsed = parsePercentInput(rateText);
    if (!parsed.ok) {
      setRateError(parsed.error);
      return;
    }
    setRateError(null);
    if (parsed.value === ratePercent) payoff.reload();
    else setRatePercent(parsed.value);
  };

  const data = payoff.data;
  let body;
  if (data === undefined && payoff.loading) {
    body = <LoadingRow label={p.debtLoading} />;
  } else if (data === undefined) {
    body = <ErrorRow message={loadErrorText(t, p.debtFailed, payoff.error)} retryLabel={p.retry} onRetry={payoff.reload} />;
  } else if (data === null) {
    body = (
      <View>
        <Text style={styles.muted}>{p.debtNoProfile}</Text>
        <TextButton title={p.goToProfile} onPress={onEditProfile} />
      </View>
    );
  } else if (data.totalDebt <= 0) {
    body = (
      <View style={styles.calm}>
        <Text style={styles.calmTitle}>{p.noDebtTitle}</Text>
        <Text style={styles.muted}>{p.noDebtText}</Text>
      </View>
    );
  } else {
    body = (
      <View>
        <Field
          label={p.rateLabel}
          value={rateText}
          onChangeText={(value) => {
            setRateText(value);
            setRateError(null);
          }}
          keyboardType="decimal-pad"
          maxLength={9}
          hint={p.rateHint}
        />
        {rateError ? <Text style={styles.fieldError}>{rateError === "invalid" ? p.rateInvalid : p.rateOutOfRange}</Text> : null}
        <PrimaryButton title={p.recalculate} onPress={recalculate} loading={payoff.loading} variant="outline" />
        {payoff.error ? (
          <ErrorRow message={loadErrorText(t, p.debtFailed, payoff.error)} retryLabel={p.retry} onRetry={payoff.reload} />
        ) : null}
        <View style={payoff.loading ? styles.refreshing : undefined}>
          <PayoffResult payoff={data} p={p} money={t.formatMoney} />
        </View>
      </View>
    );
  }

  return (
    <Card title={p.debtTitle}>
      <Subtitle text={p.debtSubtitle} />
      {body}
    </Card>
  );
}

function PayoffResult({ payoff, p, money }: { payoff: DebtPayoff; p: PanelStrings; money: (value: number) => string }) {
  return (
    <View style={styles.result}>
      {payoff.paidOff ? (
        <View style={styles.stats}>
          <Stat label={p.payoffMonths} value={payoff.months !== null ? p.months(payoff.months) : "–"} />
          <Stat label={p.totalInterest} value={money(payoff.totalInterest)} />
          <Stat label={p.totalPaid} value={money(payoff.totalPaid)} />
        </View>
      ) : (
        <View style={styles.warning}>
          <Text style={styles.warningTitle}>{p.notPaidOffTitle}</Text>
          <Text style={styles.warningText}>{p.notPaidOffText}</Text>
        </View>
      )}
      <Row label={p.totalDebt} value={money(payoff.totalDebt)} />
      <Row label={p.monthlyPayment} value={money(payoff.monthlyPayment)} />
      <Row label={p.monthlyRate} value={p.formatRate(payoff.monthlyInterestRate)} />
      <BalanceChart payoff={payoff} p={p} />
    </View>
  );
}

// remaining debt month by month (closing balance of the schedule), month 0 = today's debt
function BalanceChart({ payoff, p }: { payoff: DebtPayoff; p: PanelStrings }) {
  // no schedule when the installment does not even cover the first month's interest
  if (payoff.schedule.length === 0) return null;
  const balances = [payoff.totalDebt, ...payoff.schedule.map((month) => month.closingBalance)];
  const months = [0, ...payoff.schedule.map((month) => month.month)];
  const ticks = zeroBasedTicks(Math.max(...balances), 4);
  const yMax = ticks[ticks.length - 1];
  const yTicks = ticks.map((value) => ({ value, label: p.compactAmount(value) }));
  const longest = Math.max(...yTicks.map((tick) => tick.label.length));

  return (
    <View style={styles.chart}>
      <LineChart
        values={balances}
        yDomain={[0, yMax]}
        yTicks={yTicks}
        xTicks={labelIndices(balances.length).map((index) => ({ value: index, label: p.monthAxis(months[index]) }))}
        area
        height={180}
        marginLeft={Math.max(32, longest * 7 + 10)}
        accessibilityLabel={p.balanceChartLabel(months[months.length - 1])}
      />
      <Text style={styles.caption}>{p.balanceCaption}</Text>
    </View>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statLabel}>{label}</Text>
      <Text style={styles.statValue}>{value}</Text>
    </View>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.row}>
      <Text style={styles.rowLabel}>{label}</Text>
      <Text style={styles.rowValue}>{value}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  muted: { color: colors.muted, marginBottom: spacing.sm },
  calm: { backgroundColor: colors.successSoft, borderRadius: 10, padding: spacing.md },
  calmTitle: { color: colors.success, fontWeight: "700", marginBottom: spacing.xs },
  fieldError: { color: colors.danger, marginTop: -spacing.sm, marginBottom: spacing.sm },
  refreshing: { opacity: 0.5 },
  result: { marginTop: spacing.md },
  stats: { gap: spacing.sm, marginBottom: spacing.md },
  stat: {},
  statLabel: { color: colors.muted, fontSize: 12 },
  statValue: { color: colors.text, fontSize: 18, fontWeight: "700", fontVariant: ["tabular-nums"] },
  warning: { backgroundColor: colors.warningSoft, borderRadius: 10, padding: spacing.md, marginBottom: spacing.md },
  warningTitle: { color: colors.warning, fontWeight: "700", marginBottom: spacing.xs },
  warningText: { color: colors.text, lineHeight: 20 },
  row: { flexDirection: "row", justifyContent: "space-between", paddingVertical: spacing.xs },
  rowLabel: { color: colors.muted },
  rowValue: { color: colors.text, fontWeight: "600", fontVariant: ["tabular-nums"] },
  chart: { marginTop: spacing.md },
  caption: { color: colors.muted, fontSize: 12, marginTop: spacing.xs },
});
