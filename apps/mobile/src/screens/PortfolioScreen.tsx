import { useCallback, useEffect, useRef, useState } from "react";
import { ActivityIndicator, RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import {
  computePortfolioProposal,
  getLatestIq,
  getPortfolioOptions,
  getPortfolioProposal,
  getSavedPreferences,
  type LatestIq,
  type PortfolioOptions,
  type PortfolioProposal,
} from "../api/portfolioApi";
import Card from "../components/Card";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import ExplainPortfolio from "../components/portfolio/ExplainPortfolio";
import InvestableSteps from "../components/portfolio/InvestableSteps";
import OptionPicker from "../components/portfolio/OptionPicker";
import ProposalView from "../components/portfolio/ProposalView";
import RiskPicker from "../components/portfolio/RiskPicker";
import TrAssetReturns from "../components/portfolio/TrAssetReturns";
import {
  EMPTY_PREFERENCES,
  clampRisk,
  maxRiskForSegment,
  missingChoices,
  parsePreferences,
  riskRank,
  toChoice,
  type Preferences,
} from "../components/portfolio/choice";
import { Notice, SubTitle, portfolioStyles } from "../components/portfolio/ui";
import { useLanguage } from "../i18n";
import { portfolioErrorText, portfolioStrings } from "../i18n/portfolio";
import { formatDate } from "../lib/format";
import { colors, segmentColor, spacing } from "../theme";
import type { AuthSession } from "../types";

interface Props {
  session: AuthSession;
}

// Portfolio (CLAUDE.md 8.4): the user picks an option and a risk level up to the ceiling; the Portfolio Service
// computes the allocation and the Coach explains it. Nothing is computed in the app.
export default function PortfolioScreen({ session }: Props) {
  const { lang, t } = useLanguage();
  const p = portfolioStrings[lang];
  const userId = session.userId;

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  // undefined = not loaded, null = no IQ result yet
  const [iq, setIq] = useState<LatestIq | null | undefined>(undefined);
  const [iqError, setIqError] = useState<unknown>(null);
  const [options, setOptions] = useState<PortfolioOptions | null>(null);
  const [optionsError, setOptionsError] = useState<unknown>(null);
  const [preferences, setPreferences] = useState<Preferences>(EMPTY_PREFERENCES);
  const [proposal, setProposal] = useState<PortfolioProposal | null>(null);
  const [proposalError, setProposalError] = useState<unknown>(null);
  const [computing, setComputing] = useState(false);
  const [computeError, setComputeError] = useState<unknown>(null);
  const edited = useRef(false);

  const load = useCallback(async () => {
    setIqError(null);
    setOptionsError(null);
    setProposalError(null);
    let latest: LatestIq | null;
    try {
      latest = await getLatestIq(userId);
      setIq(latest);
    } catch (err) {
      setIqError(err);
      return;
    }
    if (!latest) return;

    const [opts, saved, prop] = await Promise.allSettled([
      getPortfolioOptions(userId),
      getSavedPreferences(userId),
      getPortfolioProposal(userId),
    ]);
    if (opts.status === "fulfilled") setOptions(opts.value);
    else setOptionsError(opts.reason);
    // start from the choice saved at the service, unless the user already changed something on this screen
    if (saved.status === "fulfilled" && !edited.current) setPreferences(parsePreferences(saved.value));
    if (prop.status === "fulfilled") setProposal(prop.value);
    else setProposalError(prop.reason);
  }, [userId]);

  useEffect(() => {
    load().finally(() => setLoading(false));
  }, [load]);

  const onRefresh = useCallback(() => {
    setRefreshing(true);
    load().finally(() => setRefreshing(false));
  }, [load]);

  const update = (patch: Partial<Preferences>) => {
    edited.current = true;
    setPreferences((current) => ({ ...current, ...patch }));
    setComputeError(null);
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color={colors.primary} />
        <Text style={[portfolioStyles.muted, styles.gapTop]}>{p.loadingIq}</Text>
      </View>
    );
  }

  const header = (
    <View style={styles.header}>
      <Text style={styles.title}>{p.title}</Text>
      <Text style={portfolioStyles.muted}>{p.intro}</Text>
    </View>
  );

  if (iqError || !iq) {
    return (
      <ScrollView contentContainerStyle={styles.container} refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}>
        {header}
        <Card title={iqError ? p.iqLoadFailed : p.noIqTitle}>
          <Text style={iqError ? portfolioStyles.error : portfolioStyles.body}>
            {iqError ? portfolioErrorText(t, p, iqError) : p.noIqText}
          </Text>
          <PrimaryButton title={p.retry} variant="outline" onPress={onRefresh} loading={refreshing} />
        </Card>
        {/* informational, the same for everyone: shown with or without a score */}
        <TrAssetReturns />
      </ScrollView>
    );
  }

  // the service's ceiling (can be below the segment); the segment only when the options call failed
  const ceiling = options?.maxRisk ?? maxRiskForSegment(iq.segment);
  const unavailable = options?.unavailableOptions ?? [];
  // a saved option the service does not offer yet counts as not chosen
  const shown: Preferences = {
    ...preferences,
    option: preferences.option && unavailable.includes(preferences.option) ? null : preferences.option,
    riskLevel: clampRisk(preferences.riskLevel, ceiling),
  };
  const lowered = options !== null && riskRank(ceiling) < riskRank(maxRiskForSegment(iq.segment));
  const investableReasons = options?.investable.reasons ?? [];
  const ceilingReasons = options
    ? [...new Set(options.reasons)].filter((code) => !investableReasons.includes(code)).map((code) => p.reason(code) ?? code)
    : [];
  const missing = missingChoices(shown, p);
  const choice = toChoice(shown);
  const chosen = [
    shown.option ? p.options[shown.option].title : null,
    shown.option === "INSTITUTION" && shown.institutionStyle ? p.styles[shown.institutionStyle].title : null,
    shown.riskLevel ? p.riskSuffix(p.levels[shown.riskLevel]) : null,
  ].filter(Boolean);

  async function compute() {
    if (!choice) return;
    setComputing(true);
    setComputeError(null);
    try {
      setProposal(await computePortfolioProposal(userId, choice));
      setProposalError(null);
    } catch (err) {
      setComputeError(err);
    } finally {
      setComputing(false);
    }
  }

  return (
    <ScrollView
      contentContainerStyle={styles.container}
      keyboardShouldPersistTaps="handled"
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      {header}

      <View style={styles.iqStrip}>
        <View style={styles.iqRow}>
          <Text style={portfolioStyles.muted}>{p.yourIq}</Text>
          <Text style={styles.iqScore}>{iq.score}</Text>
          <Text style={[styles.iqSegment, { color: segmentColor[iq.segment] }]}>{t.segments[iq.segment]}</Text>
        </View>
        <Text style={portfolioStyles.small}>{p.lastCalculated(formatDate(iq.updatedAt || iq.createdAt))}</Text>
      </View>

      <Card title={p.step1Title}>
        <Text style={[portfolioStyles.muted, styles.subtitle]}>{p.step1Subtitle}</Text>
        <OptionPicker
          p={p}
          preferences={shown}
          onChange={update}
          unavailable={unavailable}
          styleInfo={options?.institutionStyleInfo ?? []}
        />
        {optionsError ? (
          <View style={styles.gapTop}>
            <Text style={portfolioStyles.error}>
              {p.optionsLoadFailed}: {portfolioErrorText(t, p, optionsError)}
            </Text>
            <TextButton title={p.retry} onPress={onRefresh} disabled={refreshing} />
          </View>
        ) : null}
      </Card>

      <Card title={p.step2Title}>
        <Text style={[portfolioStyles.muted, styles.subtitle]}>{p.step2Subtitle}</Text>
        <RiskPicker
          p={p}
          value={shown.riskLevel}
          ceiling={ceiling}
          onChange={(level) => update({ riskLevel: level })}
          note={lowered ? p.serviceCeilingNote(iq.segment, ceiling) : undefined}
          reasons={ceilingReasons}
        />
      </Card>

      {options ? (
        <Card title={p.step3Title}>
          <Text style={[portfolioStyles.muted, styles.subtitle]}>{p.step3Subtitle}</Text>
          <InvestableSteps t={t} p={p} iqScore={options.iqScore} investable={options.investable} />
        </Card>
      ) : null}

      <Notice title={missing.length === 0 ? p.readyTitle : p.missingTitle}>
        <Text style={portfolioStyles.body}>
          {missing.length === 0 ? `${chosen.join(" · ")}. ` : `${p.missing(missing)} `}
          {shown.option === "AINVEST" ? p.ainvestNoProposal : p.computeHint}
        </Text>
        {shown.option === "AINVEST" || !choice ? null : (
          <PrimaryButton title={p.compute} onPress={compute} loading={computing} />
        )}
        {computeError ? (
          <Text style={portfolioStyles.error}>
            {p.computeFailed}: {portfolioErrorText(t, p, computeError)}
          </Text>
        ) : null}
      </Notice>

      <Card title={p.proposalTitle}>
        <Text style={[portfolioStyles.muted, styles.subtitle]}>{p.proposalSubtitle}</Text>
        {proposalError ? (
          <View>
            <Text style={portfolioStyles.error}>
              {p.proposalLoadFailed}: {portfolioErrorText(t, p, proposalError)}
            </Text>
            <TextButton title={p.retry} onPress={onRefresh} disabled={refreshing} />
          </View>
        ) : !proposal ? (
          <View>
            <Text style={styles.emptyTitle}>{p.noProposalTitle}</Text>
            <Text style={portfolioStyles.muted}>{p.noProposalText}</Text>
          </View>
        ) : (
          <View>
            <ProposalView t={t} p={p} proposal={proposal} latestIq={iq} />
            <View style={styles.divider} />
            <SubTitle>{p.coachTitle}</SubTitle>
            {/* a new proposal starts without the previous explanation */}
            <ExplainPortfolio key={proposal.proposalId} t={t} p={p} />
          </View>
        )}
      </Card>
      <TrAssetReturns />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  center: { flex: 1, alignItems: "center", justifyContent: "center", padding: spacing.xl },
  header: { marginBottom: spacing.lg },
  title: { fontSize: 22, fontWeight: "700", color: colors.text, marginBottom: spacing.xs },
  subtitle: { marginBottom: spacing.md },
  gapTop: { marginTop: spacing.sm },
  iqStrip: {
    backgroundColor: colors.card,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
    marginBottom: spacing.lg,
    gap: spacing.xs,
  },
  iqRow: { flexDirection: "row", alignItems: "baseline", gap: spacing.sm },
  iqScore: { fontSize: 26, fontWeight: "800", color: colors.text },
  iqSegment: { fontSize: 13, fontWeight: "700" },
  emptyTitle: { fontSize: 15, fontWeight: "700", color: colors.text, marginBottom: spacing.xs },
  divider: { height: 1, backgroundColor: colors.border, marginVertical: spacing.lg },
});
