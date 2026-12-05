"""Toyota LKA steering wheel button controller for 5-option lane center offset."""

CENTER_OFFSET = 0.02
SLIGHT_LEFT_OFFSET = -0.13
SLIGHT_RIGHT_OFFSET = 0.15
FAR_LEFT_OFFSET = -1.0
FAR_RIGHT_OFFSET = 1.0

LONG_PRESS_S = 0.45
DOUBLE_TAP_WINDOW_S = 0.35
BOUNCE_GUARD_S = 0.05


class ToyotaLaneOffsetController:
  """Maps Toyota LKA button gestures to 5-option lane center offsets.

  - 1 tap: toggles Slight Left (-0.13m) <-> Slight Right (+0.15m)
  - 2 quick taps: toggles Far Left (-1.0m) <-> Far Right (+1.0m)
  - Long press: snaps to Center (0.02m)
  """

  def __init__(self, initial_offset: float = CENTER_OFFSET) -> None:
    self.current_offset = float(initial_offset)
    self._last_slight = SLIGHT_LEFT_OFFSET if abs(self.current_offset - SLIGHT_LEFT_OFFSET) < 1e-4 else SLIGHT_RIGHT_OFFSET
    self._last_far = FAR_LEFT_OFFSET if self.current_offset <= -0.5 else FAR_RIGHT_OFFSET
    self._pressed_at: float | None = None
    self._long_press_handled = False
    self._pending_single_tap_at: float | None = None

  def _toggle_slight(self) -> float:
    if abs(self.current_offset - SLIGHT_LEFT_OFFSET) < 1e-4:
      target = SLIGHT_RIGHT_OFFSET
    elif abs(self.current_offset - SLIGHT_RIGHT_OFFSET) < 1e-4:
      target = SLIGHT_LEFT_OFFSET
    else:
      target = SLIGHT_LEFT_OFFSET if self._last_slight == SLIGHT_RIGHT_OFFSET else SLIGHT_RIGHT_OFFSET
    self._last_slight = target
    self.current_offset = target
    return target

  def _toggle_far(self) -> float:
    if self.current_offset <= -0.5:
      target = FAR_RIGHT_OFFSET
    elif self.current_offset >= 0.5:
      target = FAR_LEFT_OFFSET
    else:
      target = FAR_LEFT_OFFSET if self._last_far == FAR_RIGHT_OFFSET else FAR_RIGHT_OFFSET
    self._last_far = target
    self.current_offset = target
    return target

  def update(self, pressed_event: bool, released_event: bool, now: float) -> float | None:
    """Process LKA button edges and return a new target offset when committed."""
    new_offset: float | None = None

    if pressed_event:
      if self._pending_single_tap_at is not None:
        elapsed = now - self._pending_single_tap_at
        if elapsed <= BOUNCE_GUARD_S:
          # Ignore contact chatter within 50ms of release.
          return None
        if elapsed <= DOUBLE_TAP_WINDOW_S:
          # Second tap within window -> immediate Far Left <-> Far Right toggle.
          self._pending_single_tap_at = None
          self._pressed_at = now
          self._long_press_handled = True
          return self._toggle_far()
      self._pending_single_tap_at = None
      self._pressed_at = now
      self._long_press_handled = False

    if self._pressed_at is not None and not self._long_press_handled:
      if (now - self._pressed_at) >= LONG_PRESS_S:
        self._long_press_handled = True
        self._pending_single_tap_at = None
        self.current_offset = CENTER_OFFSET
        new_offset = CENTER_OFFSET

    if released_event:
      if self._pressed_at is not None and not self._long_press_handled:
        self._pending_single_tap_at = now
      self._pressed_at = None
      self._long_press_handled = False

    if self._pending_single_tap_at is not None and (now - self._pending_single_tap_at) > DOUBLE_TAP_WINDOW_S:
      self._pending_single_tap_at = None
      new_offset = self._toggle_slight()

    return new_offset
