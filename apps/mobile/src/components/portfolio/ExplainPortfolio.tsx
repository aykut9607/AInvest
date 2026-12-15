import { useEffect, useRef, useState } from "react";
import { StyleSheet, Text, View } from "react-native";
import { explainPortfolio, type PortfolioExplanation } from "../../api/portfolioApi";
import { errorText, type Strings } from "../../i18n";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { colors, spacing } from "../../theme";
import CollapsibleText from "../CollapsibleText";
import PrimaryButton from "../PrimaryButton";
import { Notice, portfolioStyles } from "./ui";

// "Koç açıklasın": the Coach explains the latest proposal (GET /ai/explain-portfolio). The AI service reads the
// proposal itself from the Portfolio Service, so nothing is sent from here.
export default function ExplainPortfolio({ t, p }: { t: Strings; p: PortfolioStrings }) {
  const [result, setResult] = useState<PortfolioExplanation | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const mounted = useRef(true);

  useEffect(
    () => () => {
      mounted.current = false;
    },
    []
  );

  async function run() {
    setLoading(true);
    setError("");
    try {
      const response = await explainPortfolio();
      if (mounted.current) setResult(response);
    } catch (err) {
      if (mounted.current) setError(errorText(t, err));
    } finally {
      if (mounted.current) setLoading(false);
    }
  }

  return (
    <View>
      {result ? (
        <View style={loading && styles.refreshing}>
          {result.source === "service" ? <Text style={[portfolioStyles.small, styles.badge]}>{p.explainedService}</Text> : null}
          {result.stale ? (
            <Notice tone="warning" title={p.staleTitle}>
              {p.explainStaleText}
            </Notice>
          ) : null}
          <View style={styles.explanation}>
            <CollapsibleText text={result.explanation} style={portfolioStyles.body} />
          </View>
        </View>
      ) : null}
      {loading ? <Text style={[portfolioStyles.small, styles.status]}>{p.explaining}</Text> : null}
      {error ? (
        <Text style={portfolioStyles.error}>
          {p.explainFailed}: {error}
        </Text>
      ) : null}
      <PrimaryButton title={result ? p.explainAgain : p.coachExplain} variant="outline" onPress={run} loading={loading} />
    </View>
  );
}

const styles = StyleSheet.create({
  refreshing: { opacity: 0.5 },
  badge: { color: colors.primary, fontWeight: "600", marginBottom: spacing.sm },
  explanation: { marginBottom: spacing.sm },
  status: { marginTop: spacing.sm },
});
