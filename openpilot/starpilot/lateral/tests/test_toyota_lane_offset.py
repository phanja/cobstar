"""Tests for Toyota LKA steering wheel lane offset gestures."""

from openpilot.starpilot.lateral.toyota_lane_offset import (
  BOUNCE_GUARD_S,
  CENTER_OFFSET,
  DOUBLE_TAP_WINDOW_S,
  FAR_LEFT_OFFSET,
  FAR_RIGHT_OFFSET,
  LONG_PRESS_S,
  SLIGHT_LEFT_OFFSET,
  SLIGHT_RIGHT_OFFSET,
  ToyotaLaneOffsetController,
)


def _tap(ctrl: ToyotaLaneOffsetController, t: float, hold_s: float = 0.08) -> float | None:
  res = ctrl.update(True, False, t)
  if res is not None:
    return res
  return ctrl.update(False, True, t + hold_s)


def test_single_tap_toggles_slight_left_and_right():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)

  # First tap -> Slight Left after double-tap window expires.
  assert _tap(ctrl, 1.0) is None
  assert ctrl.update(False, False, 1.0 + 0.08 + DOUBLE_TAP_WINDOW_S - 0.05) is None
  assert ctrl.update(False, False, 1.0 + 0.08 + DOUBLE_TAP_WINDOW_S + 0.01) == SLIGHT_LEFT_OFFSET

  # Second single tap -> Slight Right.
  assert _tap(ctrl, 2.0) is None
  assert ctrl.update(False, False, 2.0 + 0.08 + DOUBLE_TAP_WINDOW_S + 0.01) == SLIGHT_RIGHT_OFFSET

  # Third single tap -> Slight Left.
  assert _tap(ctrl, 3.0) is None
  assert ctrl.update(False, False, 3.0 + 0.08 + DOUBLE_TAP_WINDOW_S + 0.01) == SLIGHT_LEFT_OFFSET


def test_double_tap_toggles_far_left_and_right():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)

  # Two quick taps -> Far Left immediately on second press.
  assert _tap(ctrl, 1.0) is None
  assert ctrl.update(True, False, 1.2) == FAR_LEFT_OFFSET
  assert ctrl.update(False, True, 1.25) is None
  assert ctrl.update(False, False, 2.0) is None

  # Two quick taps again -> Far Right.
  assert _tap(ctrl, 3.0) is None
  assert ctrl.update(True, False, 3.2) == FAR_RIGHT_OFFSET
  assert ctrl.update(False, True, 3.25) is None


def test_long_press_snaps_to_center_without_stray_tap():
  ctrl = ToyotaLaneOffsetController(FAR_LEFT_OFFSET)

  assert ctrl.update(True, False, 1.0) is None
  assert ctrl.update(False, False, 1.0 + LONG_PRESS_S - 0.05) is None
  assert ctrl.update(False, False, 1.0 + LONG_PRESS_S + 0.01) == CENTER_OFFSET
  # Release after long press must not trigger a single tap.
  assert ctrl.update(False, True, 1.0 + LONG_PRESS_S + 0.1) is None
  assert ctrl.update(False, False, 2.5) is None
  assert ctrl.current_offset == CENTER_OFFSET


def test_initial_slight_left_toggles_to_slight_right():
  ctrl = ToyotaLaneOffsetController(SLIGHT_LEFT_OFFSET)
  assert _tap(ctrl, 1.0) is None
  assert ctrl.update(False, False, 1.0 + 0.08 + DOUBLE_TAP_WINDOW_S + 0.01) == SLIGHT_RIGHT_OFFSET


def test_bounce_guard_ignores_chatter_within_50ms():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)
  assert _tap(ctrl, 1.0) is None
  # Chatter press+release 20ms after first release must not trigger double-tap.
  assert ctrl.update(True, False, 1.0 + 0.08 + BOUNCE_GUARD_S - 0.03) is None
  assert ctrl.update(False, True, 1.0 + 0.08 + BOUNCE_GUARD_S - 0.02) is None
  # Pending single tap still commits Slight Left once double-tap window expires.
  assert ctrl.update(False, False, 1.0 + 0.08 + DOUBLE_TAP_WINDOW_S + 0.01) == SLIGHT_LEFT_OFFSET
