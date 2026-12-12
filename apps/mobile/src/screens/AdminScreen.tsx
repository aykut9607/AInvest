import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from "react-native";
import Card from "../components/Card";
import PrimaryButton from "../components/PrimaryButton";
import TextButton from "../components/TextButton";
import { getAdminStats, getAdminUsers } from "../api/adminApi";
import { errorText, useLanguage } from "../i18n";
import { formatDate, formatMoney } from "../lib/format";
import { colors, segmentColor, spacing } from "../theme";
import type { AdminStats, AdminUser, AdminUsersPage, Segment } from "../types";

interface Props {
  onLogout: () => void;
}

const PAGE_SIZE = 20;

function Iq({ label, score, segment }: { label: string; score: number | null; segment: Segment | null }) {
  return (
    <View style={styles.iqCell}>
      <Text style={styles.iqLabel}>{label}</Text>
      {score == null || !segment ? (
        <Text style={styles.muted}>—</Text>
      ) : (
        <Text style={[styles.iqValue, { color: segmentColor[segment] }]}>
          {score} {segment}
        </Text>
      )}
    </View>
  );
}

function UserCard({ user }: { user: AdminUser }) {
  const iq = user.iq;
  const f = user.finance;
  return (
    <View style={styles.user}>
      <Text style={styles.userTitle}>
        {user.label}
        {user.role === "ADMIN" ? " (admin)" : ""}
      </Text>
      <Text style={styles.muted}>
        Joined {formatDate(user.createdAt)} · e-mail {user.emailVerified ? "verified" : "not verified"}
      </Text>
      {f ? (
        <Text style={styles.finance}>
          Income {formatMoney(f.monthlyIncome)} · Expenses {formatMoney(f.monthlyExpenses)} · Installment{" "}
          {formatMoney(f.monthlyDebtPayment)} · Debt {formatMoney(f.totalDebt)} · Cash {formatMoney(f.cashReserve)} ·
          Investments {formatMoney(f.investmentAmount)}
        </Text>
      ) : (
        <Text style={styles.muted}>No profile</Text>
      )}
      {iq ? (
        <View style={styles.iqRow}>
          <Iq label="First IQ" score={iq.firstScore} segment={iq.firstSegment} />
          <Iq label="Previous" score={iq.calculations > 2 ? iq.previousScore : null} segment={iq.calculations > 2 ? iq.previousSegment : null} />
          <Iq label="Latest" score={iq.score} segment={iq.segment} />
        </View>
      ) : null}
      {iq && iq.firstScore != null ? (
        <Text style={styles.muted}>
          Since first: {iq.score - iq.firstScore > 0 ? "+" : ""}
          {iq.score - iq.firstScore}
          {iq.calculations > 2 && iq.previousScore != null
            ? ` · since previous: ${iq.score - iq.previousScore > 0 ? "+" : ""}${iq.score - iq.previousScore}`
            : ""}
          {` · ${iq.calculations} calculations`}
        </Text>
      ) : null}
    </View>
  );
}

// Admin: read-only overview of the users' financial profiles and IQ (first / previous / latest).
// Users are shown as user01, user02 ...; nothing here adds, changes or deletes a user.
export default function AdminScreen({ onLogout }: Props) {
  const { t } = useLanguage();
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [data, setData] = useState<AdminUsersPage | null>(null);
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async (next: number) => {
    setLoading(true);
    setError("");
    try {
      const [s, u] = await Promise.all([getAdminStats(), getAdminUsers(next, PAGE_SIZE)]);
      setStats(s);
      setData(u);
      setPage(next);
    } catch (err) {
      setError(errorText(t, err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load(0);
  }, [load]);

  const lastPage = data ? Math.max(0, Math.ceil(data.totalUsers / PAGE_SIZE) - 1) : 0;

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <View style={styles.header}>
        <Text style={styles.heading}>Admin panel</Text>
        <TextButton title="Sign out" onPress={onLogout} />
      </View>
      {stats ? (
        <View style={styles.stats}>
          {[
            [stats.totalUsers, "users"],
            [stats.verifiedUsers, "verified"],
            [stats.registeredLast7Days, "last 7 days"],
            [stats.admins, "admins"],
          ].map(([value, label]) => (
            <View key={String(label)} style={styles.stat}>
              <Text style={styles.statValue}>{value}</Text>
              <Text style={styles.muted}>{label}</Text>
            </View>
          ))}
        </View>
      ) : null}
      {error ? <Text style={styles.error}>{error}</Text> : null}
      {data && !data.financeAvailable ? <Text style={styles.warning}>The profile service is not answering; finance and IQ are empty.</Text> : null}
      {data && data.financeAvailable && !data.iqAvailable ? <Text style={styles.warning}>The Financial IQ service is not answering; IQ is empty.</Text> : null}
      {loading && !data ? <ActivityIndicator color={colors.primary} /> : null}
      {data ? (
        <Card title={`Users (newest first) · page ${page + 1} / ${lastPage + 1}`}>
          {data.users.map((user) => (
            <UserCard key={user.userNo} user={user} />
          ))}
        </Card>
      ) : null}
      {lastPage > 0 ? (
        <View style={styles.pager}>
          {page > 0 ? <TextButton title="‹ Previous" onPress={() => void load(page - 1)} disabled={loading} /> : <View />}
          {page < lastPage ? <TextButton title="Next ›" onPress={() => void load(page + 1)} disabled={loading} /> : <View />}
        </View>
      ) : null}
      <PrimaryButton title="Refresh" variant="outline" onPress={() => void load(page)} loading={loading} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { padding: spacing.lg, paddingBottom: spacing.xl * 2 },
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: spacing.md },
  heading: { fontSize: 22, fontWeight: "700", color: colors.text },
  stats: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginBottom: spacing.md },
  stat: { backgroundColor: colors.card, borderRadius: 10, padding: spacing.md, minWidth: "47%", flexGrow: 1 },
  statValue: { fontSize: 22, fontWeight: "800", color: colors.primary },
  user: { borderTopWidth: 1, borderTopColor: colors.border, paddingVertical: spacing.md },
  userTitle: { fontSize: 16, fontWeight: "700", color: colors.text },
  finance: { color: colors.text, marginTop: spacing.xs, lineHeight: 20 },
  iqRow: { flexDirection: "row", marginTop: spacing.sm, gap: spacing.sm },
  iqCell: { flex: 1 },
  iqLabel: { color: colors.muted, fontSize: 12 },
  iqValue: { fontWeight: "700" },
  muted: { color: colors.muted, marginTop: 2 },
  error: { color: colors.danger, marginBottom: spacing.sm },
  warning: { color: colors.warning, marginBottom: spacing.sm },
  pager: { flexDirection: "row", justifyContent: "space-between", marginVertical: spacing.sm },
});
