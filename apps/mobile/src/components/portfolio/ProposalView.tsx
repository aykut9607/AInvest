import { Linking, StyleSheet, Text, View } from "react-native";
import type { LatestIq, PortfolioProposal } from "../../api/portfolioApi";
import type { Strings } from "../../i18n";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { formatDate } from "../../lib/format";
import { colors, segmentColor, spacing } from "../../theme";
import AllocationBar from "./AllocationBar";
import { isProposalStale, safeUrl } from "./choice";
import { Bullets, KeyValue, Notice, Stat, StatRow, SubTitle, portfolioStyles } from "./ui";

interface Props {
  t: Strings;
  p: PortfolioStrings;
  proposal: PortfolioProposal;
  latestIq: LatestIq | null;
}

function preferenceSummary(p: PortfolioStrings, preferences: PortfolioProposal["preferences"]): string {
  const parts = [p.options[preferences.option]?.title ?? preferences.option];
  if (preferences.institutionStyle) parts.push(p.styles[preferences.institutionStyle]?.title ?? preferences.institutionStyle);
  parts.push(p.riskSuffix(p.levels[preferences.riskLevel] ?? preferences.riskLevel));
  if (preferences.focusAssets?.length) parts.push(p.focusSummary(preferences.focusAssets.map(p.asset).join(", ")));
  if (preferences.excludedAssets?.length) parts.push(p.excludedSummary(preferences.excludedAssets.map(p.asset).join(", ")));
  return parts.join(" · ");
}

// A proposal exactly as the Portfolio Service computed it.
export default function ProposalView({ t, p, proposal, latestIq }: Props) {
  const stale = isProposalStale(proposal, latestIq);
  const { basedOn, risk, investable } = proposal;
  const sourceUrl = safeUrl(proposal.source?.url);
  const sourceText = proposal.source?.name ? p.source(proposal.source.name, p.period(proposal.source.period)) : null;

  return (
    <View>
      {stale ? (
        <Notice tone="warning" title={p.staleTitle}>
          {p.staleText}
        </Notice>
      ) : null}

      <SubTitle>{p.basedOnTitle}</SubTitle>
      <KeyValue label={p.score}>{String(basedOn.iqScore)}</KeyValue>
      <KeyValue label={p.segment}>
        <Text style={[styles.segment, { color: segmentColor[basedOn.segment] ?? colors.text }]}>
          {t.segments[basedOn.segment] ?? basedOn.segment}
        </Text>
      </KeyValue>
      <KeyValue label={p.calculatedAt}>{formatDate(basedOn.iqCalculatedAt)}</KeyValue>
      <KeyValue label={p.scoringVersion}>{basedOn.scoringVersion}</KeyValue>
      {basedOn.appliedRule ? (
        <KeyValue label={p.appliedRule}>{t.ruleTitles[basedOn.appliedRule] ?? basedOn.appliedRule}</KeyValue>
      ) : null}

      <SubTitle>{p.riskTitle}</SubTitle>
      <KeyValue label={p.riskChosen}>{p.riskTitles[risk.chosen] ?? risk.chosen}</KeyValue>
      <KeyValue label={p.riskMaxAllowed}>{p.riskTitles[risk.maxAllowed] ?? risk.maxAllowed}</KeyValue>
      <Text style={[portfolioStyles.small, styles.gapTop]}>{p.yourChoices(preferenceSummary(p, proposal.preferences))}</Text>

      <SubTitle>{p.investableTitle}</SubTitle>
      <StatRow>
        <Stat label={p.investableShare} value={p.percent(investable.sharePercent)} />
        <Stat label={p.perMonth} value={t.formatMoney(investable.monthlyAmount)} />
        <Stat label={p.oneTime} value={t.formatMoney(investable.oneTimeAmount)} />
      </StatRow>
      <Text style={portfolioStyles.small}>{p.investableNote}</Text>

      <SubTitle>{p.allocationTitle}</SubTitle>
      <AllocationBar t={t} p={p} allocations={proposal.allocations} />

      {proposal.reasons.length > 0 ? (
        <>
          <SubTitle>{p.reasonsTitle}</SubTitle>
          <Bullets
            items={proposal.reasons.map((code) => {
              const text = p.reason(code);
              return text ?? (
                <Text style={portfolioStyles.body}>
                  <Text style={styles.code}>{code}</Text> <Text style={portfolioStyles.small}>{p.reasonUnknown}</Text>
                </Text>
              );
            })}
          />
        </>
      ) : null}

      {sourceText ? (
        sourceUrl ? (
          <Text style={[portfolioStyles.muted, styles.link, styles.gapTop]} onPress={() => Linking.openURL(sourceUrl).catch(() => {})}>
            {sourceText}
          </Text>
        ) : (
          <Text style={[portfolioStyles.muted, styles.gapTop]}>{sourceText}</Text>
        )
      ) : null}

      <View style={styles.footer}>
        <Text style={styles.badge}>{p.serviceBadge}</Text>
        <Text style={portfolioStyles.small}>{p.proposalDate(formatDate(proposal.createdAt))}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  segment: { fontSize: 13, fontWeight: "700" },
  gapTop: { marginTop: spacing.sm },
  code: { fontFamily: "monospace", fontSize: 13 },
  link: { color: colors.primary, textDecorationLine: "underline" },
  footer: { flexDirection: "row", alignItems: "center", gap: spacing.sm, marginTop: spacing.md, flexWrap: "wrap" },
  badge: {
    fontSize: 11,
    fontWeight: "600",
    color: colors.primary,
    backgroundColor: colors.background,
    borderWidth: 1,
    borderColor: colors.border,
    borderRadius: 8,
    paddingHorizontal: spacing.sm,
    paddingVertical: 2,
    overflow: "hidden",
  },
});
