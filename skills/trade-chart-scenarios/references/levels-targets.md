# Support, resistance and target selection

See the [level example](../assets/levels-example-input.json) and [level contract](levels-targets-contract.v1.json). Supply `levels` with unique IDs, kind, side, timeframe, lower and upper bounds, origin and availability, source references and construction method. Every level has an identity and its own clock. A later interpretation changes its qualification. It cannot erase an obstacle observed earlier.

For resistance use the larger of open and close through the high. For support use the low through the smaller of open and close. A separately named half-ATR construction moves half the extreme candle's prior ATR inward from its tip. Never mix these methods or widen a line retroactively. A pivot zone differs from an order node. Local swing discovery only screens geometry.

Track touch episodes on complete bars after availability. Preserve partial intersections separately. A close beyond the distal edge ends the original role. Reversal of role needs a new context and identity. An unavailable historical prefix cannot clear a level. Touch counts provide no calibrated probability or fixed decay rate.

The target request references the anchor, direction, scenario start and latest closed selection bar. Freeze the path at the candidate open. Connect overlapping intervals for dependency checks while retaining every boundary and ID. Never count multiple references to one movement as independent opportunities.

## Strict breakout

For an upward break the previous close and candidate open must be at or below resistance's upper boundary. The bullish close must clear it. Require a 0.8 through 2.5 prior ATR range and at least 80% body under the selected strict profile. The next low must remain strictly above the edge. The following close must exceed the candidate high. Mirror for a downward break at support's lower boundary. A gap across the anchor requires another model. There is no mandatory one-ATR close distance.

A subsequent close below the bullish candidate low or above the bearish candidate high invalidates this interpretation. Preserve confirmation history. A wick breach alone is insufficient. Report the close time and the earliest available evidence separately. Read [target hierarchy](target-hierarchy.md) before discussing remaining room.
