"""Toyota LKA steering wheel button controller for 5-option lane center offset."""

CENTER_OFFSET = 0.02
SLIGHT_LEFT_OFFSET = -0.13
SLIGHT_RIGHT_OFFSET = 0.15
FAR_LEFT_OFFSET = -1.0
FAR_RIGHT_OFFSET = 1.0

OFFSET_CYCLE = (
  CENTER_OFFSET,
  SLIGHT_RIGHT_OFFSET,
  FAR_RIGHT_OFFSET,
  SLIGHT_LEFT_OFFSET,
  FAR_LEFT_OFFSET,
)
BOUNCE_GUARD_S = 0.05
IDLE_RESET_S = 5.0


def _slot_index(offset: float) -> int:
  if offset <= -0.20:
    return 4  # Far Left
  if offset <= -0.06:
    return 3  # Slight Left
  if offset < 0.08:
    return 0  # Center
  if offset < 0.22:
    return 1  # Slight Right
  return 2    # Far Right


class ToyotaLaneOffsetController:
  """Cycles the 5 lane center offsets immediately on each Toyota LKA press.

  Cycle order: Center (0.02m) -> Slight Right (+0.15m) -> Far Right (+1.0m)
  -> Slight Left (-0.13m) -> Far Left (-1.0m) -> Center.
  If off-center and idle for more than IDLE_RESET_S, the first tap snaps to Center.
  """

  def __init__(self, initial_offset: float = CENTER_OFFSET) -> None:
    self._index = _slot_index(float(initial_offset))
    self.current_offset = OFFSET_CYCLE[self._index]
    self._last_tap_at: float | None = None

  def update(self, pressed_event: bool, released_event: bool, now: float) -> float | None:
    """Advance to the next lane offset immediately on an LKA press edge."""
    del released_event
    if not pressed_event:
      return None

    if self._last_tap_at is not None and (now - self._last_tap_at) <= BOUNCE_GUARD_S:
      return None

    idle = self._last_tap_at is None or (now - self._last_tap_at) > IDLE_RESET_S
    self._last_tap_at = now
    if idle and self._index != 0:
      self._index = 0
    else:
      self._index = (self._index + 1) % len(OFFSET_CYCLE)
    self.current_offset = OFFSET_CYCLE[self._index]
    return self.current_offset
