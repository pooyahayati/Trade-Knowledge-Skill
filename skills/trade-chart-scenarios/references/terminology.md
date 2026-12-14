# Trading terminology

Use these meanings consistently in chart analysis, calculations and journal interpretation. Local names reflect the Trex method and the user's selected engineering profile.

| Term | Operational meaning | Evidence |
| --- | --- | --- |
| OHLC | Open, high, low and close of one standard interval, on a specified price basis | `series.bars` |
| True range (TR) | Maximum of range and both absolute distances from the previous close | `true_range` |
| Average true range (ATR) | Wilder-smoothed TR in price units. The baseline precedes the measured candle | `baseline_atr` |
| Movement potential (APR in the workbook) | A separate price-based heuristic. Never substitute it for ATR or interpret it as annual percentage rate here | `VOL-C03` |
| Body, wick or shadow | Absolute open-close distance, and the portions of the range outside the body | `body`, `upper_wick`, `lower_wick` |
| Reference candle or master candle | A proposed candle whose extreme must be covered under the ordinary Trex route | `master_bar_id` |
| Incoming leg or preleg | The approach into the proposed reference, with a specific start, direction and intervening bars | `wave_start_id`, `preleg` |
| Cover | First subsequent close strictly beyond the opposing reference extreme | `confirmation_bar_id` in pivot evidence |
| Swing | A local high or low known after right-side bars arrive. Can propose a wave origin | `recent_sequence` |
| Pivot validation | Check the leg, master selection, first cover, extreme, zone and timing together | `validation.status` |
| Protected swing | The preceding opposite swing driving the trend extreme. A break prompts structural review | `protected` |
| Proximal and distal edges | The near and far zone edges in the direction of approach. Test a breakout at the distal edge | `near_edge`, `lower`, `upper` |
| Breakout confirmation | A closed candidate, strict stabilization and a confirming close. This is a geometric result | `decision.geometry_status` |
| Nearest obstacle | First known opposing level on the path, including an unverified level | `nearest_obstacle` |
| Structural target | A destination independently evaluated on the structure timeframe | `structural_target` |
| Target reach | Either intersection of price ranges or passage beyond the entire zone by a gap | `target_reach.kind` |
| Target touch | An observed range intersection only. Fill price and intrabar time remain unknown | `target_touch` |
| Invalidation | Close beyond the opposite candidate extreme under this profile | `decision.invalidation` |
| Scenario readiness | All applicable evidence, timing, structural and path checks hold at the cutoff | `decision.ready` |
| Activation | First eligible readiness observed after a frozen decision, within the observation window | `activation.usable_at` |
| Settlement | A contextual label for an intervening bar in wave review. Journal settlement is a separate recording operation | `settlement_bypassed` |
| Availability | Earliest time the complete required information was available. Bar time, receipt time and observation time may differ | `available_at` |

Keep the chart price basis explicit. Bid and ask are directional quote sides. Mid is a midpoint, last is a reported trade, and aggregate or indicative values are reference data. Spreads, slippage and costs remain unknown until a scoped instrument profile supplies them.
