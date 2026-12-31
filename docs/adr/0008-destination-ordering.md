# 0008: Destination order is explicit list position, validated against time

**Status:** Accepted · **Date:** 2026-12-31

## Context

Destinations are entities inside the Journey aggregate (see `docs/exercise-3.md`
§2 and §4.2). Each Destination has a closed date interval `[start_date,
end_date]`, and one-day destinations are valid. Destinations must stay within
the Journey timeframe, and their intervals may touch on a shared day but must
not overlap beyond that.

The obvious first idea was to derive the order from the dates and sort on read
or before saving. A date-only ordering breaks down as soon as several one-day
stops share the same date: their route order is real domain information that
dates alone cannot express. The model already anticipates `reorderDestinations`,
which only makes sense if the order is stored state rather than recomputed.

## Decision

1. **Order is explicit state.** The sequence of Destinations is represented by
   their position in the Journey's destination list. There is no separate
   `sequence` attribute.
2. **Adding inserts chronologically.** `add_destination` inserts the new
   Destination at the position that keeps the list ordered by `(start_date,
   end_date)`. If several Destinations have the same timeframe, the new one is
   appended after the existing ones with that timeframe. This is the initial
   order for multiple one-day stops on the same day; a future reorder command
   can change it.
3. **The invariant is monotonic non-overlap.** For every adjacent pair in the
   stored order, the previous Destination's `end_date` must not be after the
   next Destination's `start_date` (`previous.end_date <= next.start_date`).
   Checking adjacent pairs is sufficient. This allows touching intervals and
   any number of one-day stops on the same day, while rejecting true overlaps
   and day stops inside a multi-day Destination.
4. **Validation happens after insertion and before saving.** The aggregate
   checks the invariant on the resulting list; the handler saves only a valid
   Journey. Any future operation that changes Destinations or their order must
   preserve the same invariant.

## Reason (developer rationale)

A Journey can contain several stops on the same day. Their order describes the
route along those stops, so sorting by date is not enough: identical
one-day timeframes cannot be distinguished by their dates. Storing the order as
the list position keeps the route information without inventing an arbitrary
tie-breaker, and it gives a later reorder operation something real to change.

A separate `sequence` field was considered unnecessary: position already is the
sequence, and a numeric field would have to be renumbered on insertion and
reordering. Persistence must preserve list order anyway.

The monotonic non-overlap invariant keeps the original "touch, but do not
overlap" rule even though the order is explicit. It still allows multiple
one-day stops on the same date and boundary touching, but prevents a Destination
from starting before the previous one has ended.

## Alternatives considered

- **Derive order from dates on every read/save:** rejected because it cannot
  represent route order among several same-day stops; any tie-breaker would be
  arbitrary. It would also make a stored reorder meaningless.
- **Separate `sequence` attribute:** rejected because it duplicates the list
  position and requires renumbering on every insertion or reorder.
- **Append-only with validation:** `add_destination` appends and rejects any
  Destination that would break chronological order. Rejected because an earlier
  stop could no longer be added once a later one exists, and no reorder command
  exists in this slice.
- **Caller-provided position in `AddDestination`:** would give the caller full
  control, but shifts route ordering into the command and complicates the
  interface before a reorder use case exists. Rejected in favor of automatic
  chronological insertion.
- **Allow multi-day overlap with a weaker monotonicity rule:** rejected because
  it contradicts the "touch only" rule and makes the temporal meaning of the
  order unclear.

## Consequences

- `add_destination` owns both insertion and invariant enforcement; validation
  is a linear check over adjacent pairs.
- Same-day route order starts as insertion order and can later be changed by
  reorder.
- A persistence adapter must preserve the list position (for example via an
  order column) when materializing the aggregate.
- Every mutation of destinations or their order (add, change details, reorder)
  must re-check the invariant before saving.
- Tests must cover touching intervals, multiple one-day stops on the same day,
  rejected overlaps, day stops inside multi-day Destinations, and insertion
  order for equal timeframes.

## References

- `docs/exercise-3.md` §2 class diagram and §4.2 Journey aggregate
- `docs/implementation_plan.md` (Destination entity and Journey aggregate)
