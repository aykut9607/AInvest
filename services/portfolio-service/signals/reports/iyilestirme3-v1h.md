# İyileştirme 3–4: v1, H (ve HL) için öne küçük erken kâr

The far plan (30 % at 1.5R, 30 % at 3R, 20 % at 5R, 20 % at 8R; stop to entry at 1.5R, then to the previous target) wins only when 1.5R comes before the stop (~54 %). Variants put 20 % in front at 0.5R / 0.75R / 1.0R and move the stop to entry there; the rest of the ladder keeps its levels, shares (scaled to 80 %) and stop moves. Same signals, entries, stops and fees as the research trades (`step11_third.trades`). Alone and inside the algorithm (step 18 + improvement 1 B + improvement 2 V2). Also the same plans on HL (step 4).

| plan | v1 + H: 3 yıl | 1 yıl | HL: 3 yıl | 1 yıl | algoritma (v1 + H değişir) 3 yıl | kasa | 1 yıl | kasa | algoritma (v1 + H + HL değişir) 3 yıl | kasa | 1 yıl | kasa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S0 bugün (uzak plan) | 245 · %54.3 · +90.4R | 78 · %52.6 · +37.9R | 12 · %66.7 · +9.4R | 7 · %57.1 · +3.9R | 414 · %60.9 · +121.7R | 3,230 $ | 124 · %59.7 · +43.2R | 1,516 $ | 414 · %60.9 · +121.7R | 3,230 $ | 124 · %59.7 · +43.2R | 1,516 $ |
| S3 %20 0,5R'de | 297 · %64.3 · +30.9R | 101 · %64.4 · +19.8R | 12 · %75.0 · +8.2R | 7 · %71.4 · +3.9R | 466 · %66.5 · +62.3R | 1,807 $ | 147 · %66.7 · +25.1R | 1,271 $ | 466 · %66.7 · +61.0R | 1,785 $ | 147 · %67.3 · +25.1R | 1,272 $ |
| S1 %20 0,75R'de | 271 · %62.0 · +38.3R | 88 · %61.4 · +23.3R | 12 · %66.7 · +7.5R | 7 · %57.1 · +3.0R | 440 · %65.2 · +69.7R | 1,942 $ | 134 · %64.9 · +28.6R | 1,316 $ | 440 · %65.2 · +67.7R | 1,905 $ | 134 · %64.9 · +27.8R | 1,305 $ |
| S2 %20 1,0R'de | 257 · %60.3 · +55.4R | 83 · %61.4 · +29.9R | 12 · %66.7 · +8.2R | 7 · %57.1 · +3.2R | 426 · %64.3 · +86.8R | 2,300 $ | 129 · %65.1 · +35.2R | 1,405 $ | 426 · %64.3 · +85.6R | 2,273 $ | 129 · %65.1 · +34.5R | 1,396 $ |
