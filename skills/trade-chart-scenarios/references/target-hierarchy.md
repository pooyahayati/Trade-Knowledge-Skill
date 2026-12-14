# Nearest obstacle and structural destination

With [three roles](structure-mtf.md), enable `target_hierarchy.profile` equal to `own_timeframe_targets_v1` and use the explicit [target example](../assets/target-example-input.json). Review [the contract](target-hierarchy-contract.v1.json).

1. Freeze every known level at the original scenario open. Keep observation and qualification clocks distinct. A newly formed level cannot change that historic inventory. A later rejected annotation cannot make an earlier obstacle disappear.
2. Check original roles on the owning timeframe. Keep unknown history, tied near edges, conflicts and overlapping zones visible. A boundary inside an opposing zone requires review.
3. Identify the first independent opposing edge from the breakout reference, never from a later price chosen to bypass a level. Compare it with the proposed destination on the structure timeframe.
4. Only a consistent structural destination at the same near edge, with no intermediate or unresolved obstacle, supports a direct path. A supplied destination is provisional. No objective follows automatically from volatility or a desired multiple.
5. The price test begins with the breakout bar and stops at invalidation. An interval intersecting the zone is a `range_intersection`. A bar wholly beyond it is a `gap_beyond_zone`. Either can consume an objective. Only the former sets `target_touched`. A quote interval cannot establish a fill or exact intrabar chronology.

When the explicit assessment target differs from the selector result, report the former as supplied and the latter as independently reviewed. A proposed threshold can be crossed even when the selector cannot isolate a valid zone. Never roll a consumed target forward in the same scenario.
