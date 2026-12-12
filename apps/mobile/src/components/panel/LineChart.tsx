import { useState } from "react";
import { View, type LayoutChangeEvent } from "react-native";
import Svg, { Circle, Line, Path, Rect, Text as SvgText } from "react-native-svg";
import { colors } from "../../theme";

export interface ChartTick {
  value: number;
  label: string;
}

export interface ChartBand {
  from: number;
  to: number;
  color: string;
}

interface Props {
  // one value per point, evenly spaced on x (index order)
  values: number[];
  yDomain: [number, number];
  yTicks: ChartTick[];
  // labels under the x axis: value = point index
  xTicks: ChartTick[];
  bands?: ChartBand[];
  // a dot per point (its colour per point when given)
  markerColors?: string[];
  // soft wash under the line
  area?: boolean;
  // text next to the last point
  endLabel?: string;
  height?: number;
  marginLeft?: number;
  color?: string;
  accessibilityLabel: string;
}

const MARGIN = { top: 12, right: 28, bottom: 24 };

// A plain SVG line chart sized to its container (onLayout), so text keeps its size on every phone. No interaction.
export default function LineChart({
  values,
  yDomain,
  yTicks,
  xTicks,
  bands = [],
  markerColors,
  area = false,
  endLabel,
  height = 200,
  marginLeft = 32,
  color = colors.primary,
  accessibilityLabel,
}: Props) {
  const [width, setWidth] = useState(0);
  const onLayout = (event: LayoutChangeEvent) => {
    const next = Math.floor(event.nativeEvent.layout.width);
    if (next > 0 && next !== width) setWidth(next);
  };

  const plotLeft = marginLeft;
  const plotRight = Math.max(plotLeft + 1, width - MARGIN.right);
  const plotTop = MARGIN.top;
  const plotBottom = height - MARGIN.bottom;
  const [y0, y1] = yDomain;
  const xOf = (index: number) =>
    values.length <= 1 ? (plotLeft + plotRight) / 2 : plotLeft + (index / (values.length - 1)) * (plotRight - plotLeft);
  const yOf = (value: number) => (y1 === y0 ? (plotTop + plotBottom) / 2 : plotBottom - ((value - y0) / (y1 - y0)) * (plotBottom - plotTop));

  const points = values.map((value, index) => ({ x: xOf(index), y: yOf(value) }));
  const line = points.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const last = points[points.length - 1];
  const wash =
    area && points.length > 0
      ? `${line} L${last.x.toFixed(1)} ${plotBottom} L${points[0].x.toFixed(1)} ${plotBottom} Z`
      : "";

  return (
    <View onLayout={onLayout} style={{ height }} accessible accessibilityLabel={accessibilityLabel}>
      {width > 0 ? (
        <Svg width={width} height={height}>
          {bands.map((band) => (
            <Rect
              key={`${band.from}-${band.to}`}
              x={plotLeft}
              y={yOf(band.to)}
              width={plotRight - plotLeft}
              height={Math.max(0, yOf(band.from) - yOf(band.to))}
              fill={band.color}
            />
          ))}
          {yTicks.map((tick) => (
            <Line
              key={`y${tick.value}`}
              x1={plotLeft}
              x2={plotRight}
              y1={yOf(tick.value)}
              y2={yOf(tick.value)}
              stroke={colors.border}
              strokeWidth={1}
            />
          ))}
          {yTicks.map((tick) => (
            <SvgText
              key={`yl${tick.value}`}
              x={plotLeft - 6}
              y={yOf(tick.value) + 4}
              fontSize={11}
              fill={colors.muted}
              textAnchor="end"
            >
              {tick.label}
            </SvgText>
          ))}
          {xTicks.map((tick, i) => (
            <SvgText
              key={`xl${tick.value}`}
              x={xOf(tick.value)}
              y={height - 6}
              fontSize={11}
              fill={colors.muted}
              // the first and the last label stay inside the plot
              textAnchor={xTicks.length > 1 && i === 0 ? "start" : xTicks.length > 1 && i === xTicks.length - 1 ? "end" : "middle"}
            >
              {tick.label}
            </SvgText>
          ))}
          {wash ? <Path d={wash} fill={color} fillOpacity={0.12} /> : null}
          <Path d={line} stroke={color} strokeWidth={2} fill="none" strokeLinejoin="round" strokeLinecap="round" />
          {markerColors
            ? points.map((p, i) => (
                <Circle key={`m${i}`} cx={p.x} cy={p.y} r={4} fill={markerColors[i] ?? color} stroke={colors.card} strokeWidth={1.5} />
              ))
            : null}
          {endLabel && last ? (
            <SvgText x={last.x + 6} y={last.y + 4} fontSize={12} fontWeight="700" fill={colors.text}>
              {endLabel}
            </SvgText>
          ) : null}
        </Svg>
      ) : null}
    </View>
  );
}

// "nice" ticks from 0 up to the first value >= max (1, 2, 2.5 or 5 times a power of ten as the step)
export function zeroBasedTicks(max: number, count = 4): number[] {
  if (!(max > 0)) return [0];
  const raw = max / count;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const factor = [1, 2, 2.5, 5, 10].find((f) => raw / magnitude <= f + 1e-9) ?? 10;
  const step = Number((factor * magnitude).toPrecision(12));
  const steps = Math.ceil(max / step - 1e-9);
  return Array.from({ length: steps + 1 }, (_, i) => Number((i * step).toPrecision(12)));
}

// indices of `count` evenly spaced points that get a label: the first, the last and, when there is room, the middle
export function labelIndices(count: number): number[] {
  if (count <= 0) return [];
  if (count === 1) return [0];
  if (count < 5) return [0, count - 1];
  return [0, Math.round((count - 1) / 2), count - 1];
}
