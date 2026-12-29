import { formatMoney, formatPercent } from "../../lib/format";
import type { ServiceInvestable } from "../../types/portfolioService";
import { reasonText } from "./proposal";
import { tx } from "../../lib/i18n";

export interface InvestableStepsProps {
  iqScore: number;
  investable: ServiceInvestable;
}

// Where the investable share and the two amounts come from, step by step, before a proposal is computed.
// Every number is the Portfolio Service's (options.investable and its basis); nothing is computed here.
export default function InvestableSteps({ iqScore, investable }: InvestableStepsProps) {
  const { basis, sharePercent, monthlyAmount, oneTimeAmount } = investable;
  const share = formatPercent(sharePercent);
  const reasons = investable.reasons ?? [];
  const reserveFirst = reasons.includes("RESERVE_FIRST");

  return (
    <div className="stack">
      <div className="stat-row">
        <div className="stat-tile">
          <span className="stat-label">{tx("Yatırılabilir pay")}</span>
          <span className="stat-value">{share}</span>
        </div>
        <div className="stat-tile">
          <span className="stat-label">{tx("Her ay")}</span>
          <span className="stat-value">{formatMoney(monthlyAmount)}</span>
        </div>
        <div className="stat-tile">
          <span className="stat-label">{tx("Tek seferlik")}</span>
          <span className="stat-value">{formatMoney(oneTimeAmount)}</span>
        </div>
      </div>

      {basis ? (
        <ol className="investable-steps text-sm">
          <li>
            <span className="investable-step-title">{tx("Yatırılabilir pay")}</span>
            {tx("Finansal IQ'n")} {iqScore}{tx("; pay IQ − 30 kuralıyla belirlenir (en az %0, en çok %70)")}
            {reserveFirst ? tx(", ama acil durum fonun tamamlanana kadar 0'dır") : ""} → <strong>{share}</strong>.
          </li>
          <li>
            <span className="investable-step-title">{tx("Aylık artı")}</span>
            {tx("Gelir")} {formatMoney(basis.monthlyIncome)} {tx("− gider")} {formatMoney(basis.monthlyExpenses)} {tx("− taksit")}{" "}
            {formatMoney(basis.monthlyDebtPayment)} = <strong>{formatMoney(basis.monthlySurplus)}</strong>{tx(". Pay (")}{share}{tx(") uygulanınca →")}{" "}
            <strong>{tx("her ay")} {formatMoney(monthlyAmount)}</strong>.
          </li>
          <li>
            <span className="investable-step-title">{tx("Acil durum fonu")}</span>
            {basis.reserveMonths} {tx("aylık gider =")} <strong>{formatMoney(basis.emergencyFund)}</strong>{tx(". Acil fon kontrolünde nakdin tamamı ve yatırımlarının yarısı sayılır:")} {formatMoney(basis.reserve)}.
          </li>
          <li>
            <span className="investable-step-title">{tx("Serbest nakit")}</span>
            {tx("Nakdin")} {formatMoney(basis.cashReserve)}{tx("; acil durum fonunun üstünde kalan")} <strong>{formatMoney(basis.freeCash)}</strong>{tx(". Pay (")}{share}{tx(") uygulanınca →")} <strong>{tx("tek seferlik")} {formatMoney(oneTimeAmount)}</strong>.
          </li>
        </ol>
      ) : null}

      {reasons.length > 0 ? (
        <ul className="proposal-reasons">
          {reasons.map((code) => (
            <li key={code}>{reasonText(code).text}</li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}
