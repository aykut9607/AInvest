import { useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import FactorBar from "../components/FactorBar";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import { explainScore } from "../api/aiApi";
import { colors, segmentColor, spacing } from "../theme";
import type { AppliedRule, Explanation, IqResult } from "../types";

interface Props {
  result: IqResult;
  onEditProfile: () => void;
}

// labels of the factors; the list and the maximum points come from the breakdown itself (v3 factorMaximums),
// the v2 maximums are only a fallback for older servers
const FACTOR_LABELS: Record<string, string> = {
  CashReserveMonths: "Cash reserve",
  InstallmentToIncome: "Installments to income",
  NetDebtToIncome: "Net debt to income",
  DebtToIncomeRatio: "Debt to income",
  SavingsRate: "Savings rate",
  ExpenseRatio: "Expense ratio",
  Impatience: "Patience",
};
const V2_MAXIMUMS: Record<string, number> = { CashReserveMonths: 25, DebtToIncomeRatio: 25, SavingsRate: 25, ExpenseRatio: 15, Impatience: 10 };

// thresholds live in the Financial IQ service (ScoringRules.cs); these texts only explain them
const RULE_TEXT: Record<AppliedRule, string> = {
  SOLVENCY_CAP:
    "Your debt is high compared with what you have and earn, so the score is capped whatever the other factors say.",
  WEALTH_RUNWAY:
    "Your cash and investments cover your expenses for a very long time, so the score is set by that runway.",
  VERY_HIGH_INCOME:
    "Your monthly income is 1,000,000 or more and your debt (minus cash and investments) is at most one year of income. At this level a cash reserve builds up quickly, so the score is set to 100.",
  VERY_HIGH_WEALTH:
    "Your cash and investments minus your debt are 10,000,000 or more. This covers your expenses for a very long time, so the score is set to 100.",
  EXTREME_DEBT:
    "Your debt minus your cash and investments is 100,000,000 or more, which your income cannot carry. The score is set to 0.",
};

export default function ResultScreen({ result, onEditProfile }: Props) {
  const [explanation, setExplanation] = useState<Explanation | null>(null);
  const [explaining, setExplaining] = useState(false);
  const [error, setError] = useState("");
  // advisor, 12 Dec: only the first paragraph of the explanation is shown until the user opens the rest
  const [expanded, setExpanded] = useState(false);
  const paragraphs = (explanation?.explanation ?? "").split(/\n+/).map((part) => part.trim()).filter(Boolean);

  const accent = segmentColor[result.segment];
  const breakdown = result.breakdown;

  const handleExplain = async () => {
    setExplaining(true);
    setError("");
    try {
      setExpanded(false);
      setExplanation(await explainScore(result.score, result.segment, result.breakdown));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not get an explanation.");
    } finally {
      setExplaining(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.scoreBlock}>
        <View style={[styles.scoreRing, { borderColor: accent }]}>
          <Text style={[styles.score, { color: accent }]}>{result.score}</Text>
          <Text style={styles.scoreMax}>/ 100</Text>
        </View>
        <View style={[styles.segmentBadge, { backgroundColor: accent }]}>
          <Text style={styles.segmentText}>{result.segment}</Text>
        </View>
        <Text style={styles.caption}>Financial IQ</Text>
      </View>

      {breakdown?.appliedRule ? (
        <Card title="How this score was set">
          <Text style={styles.ruleText}>{RULE_TEXT[breakdown.appliedRule] ?? breakdown.appliedRule}</Text>
        </Card>
      ) : null}

      {breakdown ? (
        <Card title="Score breakdown">
          {Object.keys(breakdown.factors).map((key) => (
            <FactorBar
              key={key}
              label={FACTOR_LABELS[key] ?? key}
              points={breakdown.factors[key] ?? 0}
              max={breakdown.factorMaximums?.[key] ?? V2_MAXIMUMS[key] ?? 0}
            />
          ))}
        </Card>
      ) : null}

      {breakdown && breakdown.warnings.length > 0 ? (
        <Card title="Warnings">
          {breakdown.warnings.map((warning) => (
            <View key={warning} style={styles.warningRow}>
              <View style={styles.warningDot} />
              <Text style={styles.warningText}>{warning}</Text>
            </View>
          ))}
        </Card>
      ) : null}

      <Card title="AI explanation">
        {explanation ? (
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
                title={expanded ? "Show less" : `Read more (${paragraphs.length - 1} more)`}
                onPress={() => setExpanded(!expanded)}
              />
            ) : null}
          </View>
        ) : (
          <Text style={styles.muted}>Ask the AI service why your score looks like this.</Text>
        )}
        {error ? <Text style={styles.error}>{error}</Text> : null}
        <PrimaryButton
          title={explanation ? "Explain again" : "Explain my score"}
          onPress={handleExplain}
          loading={explaining}
          variant="outline"
        />
      </Card>

      <PrimaryButton title="Edit profile" onPress={onEditProfile} />
    </ScrollView>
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
  warningRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.sm },
  warningDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.warning, marginRight: spacing.sm },
  warningText: { color: colors.text, flex: 1 },
  ruleText: { color: colors.text, lineHeight: 20 },
  explanation: { color: colors.text, fontSize: 15, lineHeight: 22 },
  paragraph: { marginTop: spacing.sm },
  muted: { color: colors.muted },
  error: { color: colors.danger, marginTop: spacing.sm },
});
