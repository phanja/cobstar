"""Toyota LKA steering wheel button controller for 5-option lane center offset."""

CENTER_OFFSET = 0.02
SLIGHT_LEFT_OFFSET = -0.13
SLIGHT_RIGHT_OFFSET = 0.15
FAR_LEFT_OFFSET = -1.0
FAR_RIGHT_OFFSET = 1.0

TAP_WINDOW_S = 0.45
BOUNCE_GUARD_S = 0.05


class ToyotaLaneOffsetController:
  """Maps Toyota LKA button tap counts to 5-option lane center offsets.

  Toyota's camera reports LKA button presses as instantaneous toggle edges
  (no hold/long-press duration), so gestures use tap counts within TAP_WINDOW_S:
  - 1 tap: toggles Slight Right (+0.15m) <-> Slight Left (-0.13m)
  - 2 taps: toggles Far Right (+1.0m) <-> Far Left (-1.0m)
  - 3 taps: snaps immediately to Center (0.02m)
  """

  def __init__(self, initial_offset: float = CENTER_OFFSET) -> None:
    self.current_offset = float(initial_offset)
    self._last_slight = SLIGHT_RIGHT_OFFSET if abs(self.current_offset - SLIGHT_RIGHT_OFFSET) < 1e-4 else SLIGHT_LEFT_OFFSET
    self._last_far = FAR_RIGHT_OFFSET if self.current_offset >= 0.5 else FAR_LEFT_OFFSET
    self._tap_count = 0
    self._last_tap_at: float | None = None

  def _toggle_slight(self) -> float:
    if abs(self.current_offset - SLIGHT_RIGHT_OFFSET) < 1e-4:
      target = SLIGHT_LEFT_OFFSET
    elif abs(self.current_offset - SLIGHT_LEFT_OFFSET) < 1e-4:
      target = SLIGHT_RIGHT_OFFSET
    else:
      target = SLIGHT_RIGHT_OFFSET if self._last_slight == SLIGHT_LEFT_OFFSET else SLIGHT_LEFT_OFFSET
    self._last_slight = target
    self.current_offset = target
    return target

  def _toggle_far(self) -> float:
    if self.current_offset >= 0.5:
      target = FAR_LEFT_OFFSET
    elif self.current_offset <= -0.5:
      target = FAR_RIGHT_OFFSET
    else:
      target = FAR_RIGHT_OFFSET if self._last_far == FAR_LEFT_OFFSET else FAR_LEFT_OFFSET
    self._last_far = target
    self.current_offset = target
    return target

  def update(self, pressed_event: bool, released_event: bool, now: float) -> float | None:
    """Process LKA button edges and return a new target offset when committed."""
    del released_event  # Toyota camera emits press+release on the same frame.

    if pressed_event:
      if self._last_tap_at is not None:
        elapsed = now - self._last_tap_at
        if elapsed <= BOUNCE_GUARD_S:
          return None
        if elapsed <= TAP_WINDOW_S:
          self._tap_count += 1
        else:
          self._tap_count = 1
      else:
        self._tap_count = 1
      self._last_tap_at = now

      if self._tap_count >= 3:
        self._tap_count = 0
        self._last_tap_at = None
        self.current_offset = CENTER_OFFSET
        return CENTER_OFFSET
      return None

    if self._tap_count > 0 and self._last_tap_at is not None and (now - self._last_tap_at) > TAP_WINDOW_S:
      count = self._tap_count
      self._tap_count = 0
      self._last_tap_at = None
      if count == 1:
        return self._toggle_slight()
      if count == 2:
        return self._toggle_far()

    return None
