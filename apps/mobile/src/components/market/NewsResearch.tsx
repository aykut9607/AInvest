import { useCallback, useEffect, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { getNewsResearch, type NewsResearch, type ResearchAsset } from "../../api/marketApi";
import { colors, spacing } from "../../theme";
import Card from "../Card";
import PrimaryButton from "../PrimaryButton";
import { useMarket } from "./format";
import { Badge, Body, Bullets, Empty, ErrorBox, Heading, Loading, Muted, Table, type Cell, type Tone } from "./parts";

// Aykut's news and fear study. Only the short intro is on the screen; the study itself is requested and shown after
// "Çalışmayı aç", like the web. Its texts come from the server in Turkish and are shown as sent.

const SIGNIFICANT = 0.05;
const STRENGTH_TONE: Record<string, Tone> = { STRONG: "good", MEDIUM: "info", WEAK: "warning", NONE: "neutral", DESCRIPTIVE: "neutral" };

export function NewsResearchCard() {
  const { m } = useMarket();
  const [open, setOpen] = useState(false);
  return (
    <Card title={m.researchTitle}>
      <Muted>{m.researchSubtitle}</Muted>
      <View style={styles.gap} />
      <Body>{m.researchIntro}</Body>
      <View style={styles.gap} />
      {open ? <StudyLoader /> : <PrimaryButton title={m.openStudy} onPress={() => setOpen(true)} />}
    </Card>
  );
}

// mounted only after the tap, so the study is requested only then
function StudyLoader() {
  const { m, error } = useMarket();
  const [study, setStudy] = useState<NewsResearch | null | undefined>(undefined);
  const [failure, setFailure] = useState<unknown>(null);

  const load = useCallback(() => {
    let alive = true;
    setStudy(undefined);
    setFailure(null);
    getNewsResearch()
      .then((s) => alive && setStudy(s))
      .catch((err) => alive && setFailure(err));
    return () => {
      alive = false;
    };
  }, []);

  useEffect(load, [load]);

  if (failure) return <ErrorBox text={error(failure)} retry={m.retry} onRetry={load} />;
  if (study === undefined) return <Loading label={m.studyLoading} />;
  if (study === null) return <Empty title={m.noStudyTitle} text={m.noStudyText} />;
  return <StudyBody study={study} />;
}

function StudyBody({ study }: { study: NewsResearch }) {
  const { m, f } = useMarket();
  const pCell = (p: number | null): Cell => ({ text: f.pValue(p), bold: p !== null && p < SIGNIFICANT });
  const score = (v: number | null) => (v === null ? m.dash : f.signed(v, 2));
  const ret = (v: number | null) => (v === null ? m.dash : f.signedPercent(v, 1));
  return (
    <View>
      <Heading>{study.title}</Heading>
      <Body>{study.summary}</Body>
      <View style={styles.gap} />
      <Muted>{m.studyData(f.isoDay(study.from), f.isoDay(study.to))}</Muted>

      {study.assets.map((a) => (
        <AssetSection key={a.asset} a={a} pCell={pCell} score={score} ret={ret} />
      ))}

      <Heading>{study.signal.title}</Heading>
      <Badge tone={study.signal.worked ? "info" : "warning"}>{study.signal.worked ? m.worked : m.notWorked}</Badge>
      <View style={styles.gap} />
      <Body bold>{study.signal.verdict}</Body>
      <View style={styles.gap} />
      <Bullets items={study.signal.text} />
      <Table
        headers={[m.market, m.next, m.newsReturn, m.worstNews, m.bestNews, m.mostFearful, m.calmest, m.allDays]}
        firstWidth={90}
        width={110}
        rows={study.assets.flatMap((a) =>
          a.forward.map((x) => [
            { text: a.name, bold: true },
            m.dayCount(x.horizonDays),
            score(x.newsCorrelation),
            ret(x.worstNewsReturnPercent),
            ret(x.bestNewsReturnPercent),
            ret(x.mostFearfulReturnPercent),
            ret(x.calmestReturnPercent),
            ret(x.allDaysReturnPercent),
          ])
        )}
      />
      <Muted>{m.forwardNote}</Muted>

      {study.longTerm ? (
        <>
          <Heading>{m.longTermTitle}</Heading>
          <Muted>{study.longTerm.intro}</Muted>
          {study.longTerm.statements.map((s) => (
            <View key={s.id} style={styles.statement}>
              <Badge tone={STRENGTH_TONE[s.strength] ?? "neutral"}>{m.strength[s.strength] ?? s.strength}</Badge>
              <Body>{s.text}</Body>
            </View>
          ))}
        </>
      ) : null}

      {study.method.length ? (
        <>
          <Heading>{m.method}</Heading>
          <Bullets items={study.method} />
        </>
      ) : null}
      {study.limits.length ? (
        <>
          <Heading>{m.limits}</Heading>
          <Bullets items={study.limits} />
        </>
      ) : null}
    </View>
  );
}

function AssetSection({
  a,
  pCell,
  score,
  ret,
}: {
  a: ResearchAsset;
  pCell: (p: number | null) => Cell;
  score: (v: number | null) => string;
  ret: (v: number | null) => string;
}) {
  const { m, f } = useMarket();
  const [pivots, setPivots] = useState(false);
  const level = (v: number | null) => (v === null ? m.dash : f.plain(v, 1));
  return (
    <View>
      <Heading>{a.name}</Heading>
      <Muted>
        {m.assetMeta(a.news, a.gauge, a.gaugeNote, f.percent(a.zigzagPercent), a.coveredDays, f.isoDay(a.from), f.isoDay(a.to))}
      </Muted>
      <Table
        headers={[m.days, m.count, m.newsScore, "p", m.newsScoreExPrice, "p", a.gauge, "p"]}
        rows={a.zones.map((z) => [
          { text: m.zones[z.zone] ?? z.zone, bold: true },
          String(z.n),
          score(z.newsScore),
          pCell(z.newsScoreP),
          score(z.newsScoreExPrice),
          pCell(z.newsScoreExPriceP),
          level(z.fear),
          pCell(z.fearP),
        ])}
      />
      {a.text.map((line) => (
        <View key={line} style={styles.paragraph}>
          <Body>{line}</Body>
        </View>
      ))}
      {a.pivots.length ? (
        <>
          <Pressable onPress={() => setPivots((v) => !v)} accessibilityRole="button" hitSlop={6}>
            <Text style={styles.link}>{pivots ? m.hidePivots : m.showPivots(a.pivots.length)}</Text>
          </Pressable>
          {pivots ? (
            <Table
              headers={[m.date, m.type, m.price, m.newsScore, m.newsScoreExPrice, a.gauge, m.nextMove]}
              firstWidth={90}
              rows={a.pivots.map((p) => [
                f.isoDay(p.date),
                p.zone === "DIP" ? m.dip : m.top,
                f.plain(p.price, 0),
                score(p.newsScore),
                score(p.newsScoreExPrice),
                level(p.fear),
                ret(p.nextMovePercent),
              ])}
            />
          ) : null}
        </>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  gap: { height: spacing.sm },
  paragraph: { marginBottom: spacing.sm },
  statement: { gap: spacing.xs, marginTop: spacing.sm },
  link: { color: colors.primary, fontWeight: "600", fontSize: 13, paddingVertical: spacing.sm },
});
