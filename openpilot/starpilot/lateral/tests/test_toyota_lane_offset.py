"""Tests for Toyota LKA steering wheel lane offset gestures."""

from openpilot.starpilot.lateral.toyota_lane_offset import (
  BOUNCE_GUARD_S,
  CENTER_OFFSET,
  FAR_LEFT_OFFSET,
  FAR_RIGHT_OFFSET,
  SLIGHT_LEFT_OFFSET,
  SLIGHT_RIGHT_OFFSET,
  TAP_WINDOW_S,
  ToyotaLaneOffsetController,
)


def _toyota_press(ctrl: ToyotaLaneOffsetController, t: float) -> float | None:
  return ctrl.update(True, True, t)


def test_single_tap_toggles_slight_right_and_left():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)

  assert _toyota_press(ctrl, 1.0) is None
  assert ctrl.update(False, False, 1.0 + TAP_WINDOW_S - 0.05) is None
  assert ctrl.update(False, False, 1.0 + TAP_WINDOW_S + 0.01) == SLIGHT_RIGHT_OFFSET

  assert _toyota_press(ctrl, 2.0) is None
  assert ctrl.update(False, False, 2.0 + TAP_WINDOW_S + 0.01) == SLIGHT_LEFT_OFFSET

  assert _toyota_press(ctrl, 3.0) is None
  assert ctrl.update(False, False, 3.0 + TAP_WINDOW_S + 0.01) == SLIGHT_RIGHT_OFFSET


def test_double_tap_toggles_far_right_and_left():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)

  # Two taps 0.25s apart (within 0.45s window) -> Far Right after window expires.
  assert _toyota_press(ctrl, 1.0) is None
  assert _toyota_press(ctrl, 1.25) is None
  assert ctrl.update(False, False, 1.25 + TAP_WINDOW_S - 0.05) is None
  assert ctrl.update(False, False, 1.25 + TAP_WINDOW_S + 0.01) == FAR_RIGHT_OFFSET

  # Two taps again -> Far Left.
  assert _toyota_press(ctrl, 3.0) is None
  assert _toyota_press(ctrl, 3.25) is None
  assert ctrl.update(False, False, 3.25 + TAP_WINDOW_S + 0.01) == FAR_LEFT_OFFSET


def test_triple_tap_snaps_to_center_immediately():
  ctrl = ToyotaLaneOffsetController(FAR_RIGHT_OFFSET)

  assert _toyota_press(ctrl, 1.0) is None
  assert _toyota_press(ctrl, 1.25) is None
  assert _toyota_press(ctrl, 1.50) == CENTER_OFFSET
  assert ctrl.update(False, False, 2.5) is None
  assert ctrl.current_offset == CENTER_OFFSET


def test_initial_slight_right_toggles_to_slight_left():
  ctrl = ToyotaLaneOffsetController(SLIGHT_RIGHT_OFFSET)
  assert _toyota_press(ctrl, 1.0) is None
  assert ctrl.update(False, False, 1.0 + TAP_WINDOW_S + 0.01) == SLIGHT_LEFT_OFFSET


def test_bounce_guard_ignores_chatter_within_50ms():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)
  assert _toyota_press(ctrl, 1.0) is None
  assert _toyota_press(ctrl, 1.0 + BOUNCE_GUARD_S - 0.02) is None
  assert ctrl.update(False, False, 1.0 + TAP_WINDOW_S + 0.01) == SLIGHT_RIGHT_OFFSET
