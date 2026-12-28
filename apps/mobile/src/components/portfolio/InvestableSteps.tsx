import { StyleSheet, Text, View } from "react-native";
import type { ServiceInvestable } from "../../api/portfolioApi";
import type { Strings } from "../../i18n";
import type { PortfolioStrings } from "../../i18n/portfolio";
import { spacing } from "../../theme";
import { Bullets, Stat, StatRow, portfolioStyles } from "./ui";

interface Props {
  t: Strings;
  p: PortfolioStrings;
  iqScore: number;
  investable: ServiceInvestable;
}

// Step 3: where the investable share and the two amounts come from. Every number is the Portfolio Service's.
export default function InvestableSteps({ t, p, iqScore, investable }: Props) {
  const { basis, sharePercent, monthlyAmount, oneTimeAmount } = investable;
  const share = p.percent(sharePercent);
  const money = t.formatMoney;
  const reasons = investable.reasons ?? [];

  const steps = basis
    ? [
        { title: p.stepShareTitle, text: p.stepShare(iqScore, share, reasons.includes("RESERVE_FIRST")) },
        {
          title: p.stepSurplusTitle,
          text: p.stepSurplus(
            money(basis.monthlyIncome),
            money(basis.monthlyExpenses),
            money(basis.monthlyDebtPayment),
            money(basis.monthlySurplus),
            share,
            money(monthlyAmount)
          ),
        },
        { title: p.stepReserveTitle, text: p.stepReserve(basis.reserveMonths, money(basis.emergencyFund), money(basis.reserve)) },
        { title: p.stepFreeCashTitle, text: p.stepFreeCash(money(basis.cashReserve), money(basis.freeCash), share, money(oneTimeAmount)) },
      ]
    : [];

  return (
    <View>
      <StatRow>
        <Stat label={p.investableShare} value={share} />
        <Stat label={p.perMonth} value={money(monthlyAmount)} />
        <Stat label={p.oneTime} value={money(oneTimeAmount)} />
      </StatRow>
      {steps.map((step, index) => (
        <View key={step.title} style={styles.step}>
          <Text style={styles.stepTitle}>{`${index + 1}. ${step.title}`}</Text>
          <Text style={portfolioStyles.body}>{step.text}</Text>
        </View>
      ))}
      {reasons.length > 0 ? <Bullets items={reasons.map((code) => p.reason(code) ?? code)} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  step: { marginBottom: spacing.sm },
  stepTitle: { fontSize: 13, fontWeight: "700", marginBottom: 2 },
});
