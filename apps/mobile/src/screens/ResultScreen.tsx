import { useEffect, useRef, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import FactorBar from "../components/FactorBar";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import DebtPayoffCard from "../components/panel/DebtPayoffCard";
import PaymentHabitsCard from "../components/panel/PaymentHabitsCard";
import TrendCard from "../components/panel/TrendCard";
import { ErrorRow, LoadingRow, loadErrorText, useLoad } from "../components/panel/common";
import { explainScore } from "../api/aiApi";
import { getLatestIq, type LatestIq } from "../api/panelApi";
import { errorText, useLanguage } from "../i18n";
import { panelStrings } from "../i18n/panel";
import { formatDate } from "../lib/format";
import { colors, segmentColor, spacing } from "../theme";
import type { AuthSession, Explanation, FactorBreakdown, IqResult } from "../types";

// display order for the factors of scoring v2 and v3; an unknown key follows in the order it came (labels: src/i18n)
const FACTOR_ORDER = [
  "CashReserveMonths",
  "DebtToIncomeRatio",
  "InstallmentToIncome",
  "NetDebtToIncome",
  "SavingsRate",
  "ExpenseRatio",
  "Impatience",
];

// v2 sends no factorMaximums; its fixed weights (25/25/25/15/10)
const V2_MAXIMUMS: Record<string, number> = {
  CashReserveMonths: 25,
  DebtToIncomeRatio: 25,
  SavingsRate: 25,
  ExpenseRatio: 15,
  Impatience: 10,
};

// the rows come from the breakdown itself, so a new scoring version needs no app release (same logic as the web's factorRows)
export function factorRows(
  breakdown: FactorBreakdown,
  labels: Record<string, string>
): { key: string; label: string; points: number; max: number }[] {
  const fallback = !breakdown.version || breakdown.version === "v2" ? V2_MAXIMUMS : {};
  const rank = (k: string) => (FACTOR_ORDER.indexOf(k) === -1 ? Number.MAX_SAFE_INTEGER : FACTOR_ORDER.indexOf(k));
  return Object.keys(breakdown.factors)
    .sort((a, b) => rank(a) - rank(b))
    .map((key) => ({
      key,
      label: labels[key] ?? key,
      points: Number(breakdown.factors[key]) || 0,
      max: breakdown.factorMaximums?.[key] ?? fallback[key] ?? 0,
    }));
}

interface Props {
  session: AuthSession;
  // the result of a calculation just made; null when the tab was opened directly (the latest score is loaded then)
  result: IqResult | null;
  onEditProfile: () => void;
}

export default function ResultScreen({ session, result, onEditProfile }: Props) {
  const { t, lang } = useLanguage();
  const p = panelStrings[lang];
  const [refreshKey, setRefreshKey] = useState(0);
  const [pulled, setPulled] = useState(false);

  // a new calculation while the panel is open reloads everything (skipped on mount, the first load runs anyway)
  const firstResult = useRef(true);
  useEffect(() => {
    if (firstResult.current) {
      firstResult.current = false;
      return;
    }
    setRefreshKey((key) => key + 1);
  }, [result]);

  const reloadKey = String(refreshKey);
  const latest = useLoad(() => getLatestIq(session.userId), `${session.userId}|${reloadKey}`);

  useEffect(() => {
    if (!latest.loading) setPulled(false);
  }, [latest.loading]);

  const onRefresh = () => {
    setPulled(true);
    setRefreshKey((key) => key + 1);
  };

  // /latest wins once loaded (the service's own record with its time and AI status); until then, or when it
  // fails, the calculation just made is shown
  const shown: LatestIq | null =
    latest.data ?? (result ? { ...result, calculatedAt: null, aiStatus: null, aiExplanation: null } : null);

  let content;
  if (shown) {
    content = (
      <>
        <ScoreSection key={resultKey(shown)} result={shown} />
        <TrendCard userId={session.userId} reloadKey={reloadKey} onEditProfile={onEditProfile} />
        <DebtPayoffCard userId={session.userId} reloadKey={reloadKey} onEditProfile={onEditProfile} />
        <PaymentHabitsCard userId={session.userId} reloadKey={reloadKey} />
        <PrimaryButton title={t.editProfile} onPress={onEditProfile} />
      </>
    );
  } else if (latest.data === null) {
    content = (
      <Card title={p.noScoreTitle}>
        <Text style={styles.muted}>{p.noScoreText}</Text>
        <View style={styles.gap} />
        <PrimaryButton title={p.goToProfile} onPress={onEditProfile} />
      </Card>
    );
  } else if (latest.loading) {
    content = <LoadingRow label={p.loadingResult} />;
  } else {
    content = <ErrorRow message={loadErrorText(t, p.resultFailed, latest.error)} retryLabel={p.retry} onRetry={latest.reload} />;
  }

  return (
    <ScrollView
      contentContainerStyle={styles.container}
      refreshControl={<RefreshControl refreshing={pulled} onRefresh={onRefresh} />}
    >
      {content}
    </ScrollView>
  );
}

function resultKey(result: LatestIq): string {
  return `${result.score}|${result.segment}|${result.calculatedAt ?? ""}|${JSON.stringify(result.breakdown)}`;
}

// the score ring, how the score was set, the breakdown, the warnings and the Coach (keyed by the result, so a new
// result starts without the previous Coach answer)
function ScoreSection({ result }: { result: LatestIq }) {
  const { t, lang } = useLanguage();
  const p = panelStrings[lang];
  const [explanation, setExplanation] = useState<Explanation | null>(null);
  const [explaining, setExplaining] = useState(false);
  const [error, setError] = useState("");
  // advisor, 12 Dec: only the first paragraph of the explanation is shown until the user opens the rest
  const [expanded, setExpanded] = useState(false);

  const accent = segmentColor[result.segment];
  const breakdown = result.breakdown;
  const aiStatus = result.aiStatus ? p.aiStatus[result.aiStatus] : null;
  // the explanation the AI wrote on its own for this result (Kafka saga), until the user asks for a new one
  const coachText = explanation?.explanation ?? (result.aiStatus === "COMPLETE" ? result.aiExplanation : null);
  const paragraphs = (coachText ?? "").split(/\n+/).map((part) => part.trim()).filter(Boolean);

  const handleExplain = async () => {
    setExplaining(true);
    setError("");
    try {
      setExpanded(false);
      setExplanation(await explainScore(result.score, result.segment, result.breakdown));
    } catch (err) {
      setError(errorText(t, err));
    } finally {
      setExplaining(false);
    }
  };

  return (
    <>
      <View style={styles.scoreBlock}>
        <View style={[styles.scoreRing, { borderColor: accent }]}>
          <Text style={[styles.score, { color: accent }]}>{result.score}</Text>
          <Text style={styles.scoreMax}>/ 100</Text>
        </View>
        <View style={[styles.segmentBadge, { backgroundColor: accent }]}>
          <Text style={styles.segmentText}>{t.segments[result.segment] ?? result.segment}</Text>
        </View>
        <Text style={styles.caption}>{t.financialIq}</Text>
        {result.calculatedAt ? <Text style={styles.calculatedAt}>{p.calculatedAt(formatDate(result.calculatedAt))}</Text> : null}
      </View>

      {breakdown?.appliedRule ? (
        <Card title={t.howScoreWasSet}>
          <Text style={styles.ruleTitle}>{t.ruleTitles[breakdown.appliedRule] ?? breakdown.appliedRule}</Text>
          <Text style={styles.ruleText}>{t.ruleTexts[breakdown.appliedRule] ?? ""}</Text>
        </Card>
      ) : null}

      {breakdown ? (
        <Card title={t.scoreBreakdown}>
          {factorRows(breakdown, t.factorLabels).map((factor) => (
            <FactorBar key={factor.key} label={factor.label} points={factor.points} max={factor.max} />
          ))}
        </Card>
      ) : null}

      {breakdown && breakdown.warnings.length > 0 ? (
        <Card title={t.warnings}>
          {breakdown.warnings.map((warning) => (
            <View key={warning} style={styles.warningRow}>
              <View style={styles.warningDot} />
              <Text style={styles.warningText}>{t.warning(warning)}</Text>
            </View>
          ))}
        </Card>
      ) : null}

      <Card title={t.coach}>
        {aiStatus && !explanation ? (
          <View style={styles.aiStatus}>
            <Text style={styles.aiStatusLabel}>{aiStatus.label}</Text>
            <Text style={styles.muted}>{aiStatus.text}</Text>
          </View>
        ) : null}
        {coachText ? (
          <View>
            <Text style={styles.explanation}>{paragraphs[0] ?? ""}</Text>
            {expanded
              ? paragraphs.slice(1).map((paragraph, index) => (
                  <Text key={index} style={[styles.explanation, styles.paragraph]}>
                    {paragraph}
                  </Text>
                ))
              : null}
            {paragraphs.length > 1 ? (
              <TextButton
                title={expanded ? t.showLess : t.readMore(paragraphs.length - 1)}
                onPress={() => setExpanded(!expanded)}
              />
            ) : null}
          </View>
        ) : (
          <Text style={styles.muted}>{t.coachPrompt}</Text>
        )}
        {error ? <Text style={styles.error}>{error}</Text> : null}
        <PrimaryButton
          title={coachText ? t.explainAgain : t.explainMyScore}
          onPress={handleExplain}
          loading={explaining}
          variant="outline"
        />
      </Card>
    </>
  );
}

const styles = StyleSheet.create({
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  scoreBlock: { alignItems: "center", marginVertical: spacing.lg },
  scoreRing: {
    width: 160,
    height: 160,
    borderRadius: 80,
    borderWidth: 10,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.card,
  },
  score: { fontSize: 52, fontWeight: "800", fontVariant: ["tabular-nums"] },
  scoreMax: { color: colors.muted, marginTop: -4 },
  segmentBadge: { marginTop: spacing.md, paddingHorizontal: spacing.lg, paddingVertical: spacing.xs, borderRadius: 20 },
  segmentText: { color: "#FFFFFF", fontWeight: "700", letterSpacing: 1 },
  caption: { color: colors.muted, marginTop: spacing.sm },
  calculatedAt: { color: colors.muted, fontSize: 12, marginTop: spacing.xs },
  aiStatus: { marginBottom: spacing.sm },
  aiStatusLabel: { color: colors.text, fontWeight: "700", marginBottom: 2 },
  gap: { height: spacing.md },
  warningRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.sm },
  warningDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.warning, marginRight: spacing.sm },
  warningText: { color: colors.text, flex: 1 },
  ruleTitle: { color: colors.text, fontWeight: "700", marginBottom: spacing.xs },
  ruleText: { color: colors.text, lineHeight: 20 },
  explanation: { color: colors.text, fontSize: 15, lineHeight: 22 },
  paragraph: { marginTop: spacing.sm },
  muted: { color: colors.muted },
  error: { color: colors.danger, marginTop: spacing.sm },
});
