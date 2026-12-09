"""Tests for Toyota LKA steering wheel lane offset cycling."""

from openpilot.starpilot.lateral.toyota_lane_offset import (
  BOUNCE_GUARD_S,
  CENTER_OFFSET,
  FAR_LEFT_OFFSET,
  FAR_RIGHT_OFFSET,
  IDLE_RESET_S,
  SLIGHT_LEFT_OFFSET,
  SLIGHT_RIGHT_OFFSET,
  ToyotaLaneOffsetController,
)


def _toyota_press(ctrl: ToyotaLaneOffsetController, t: float) -> float | None:
  return ctrl.update(True, True, t)


def test_single_press_cycles_all_five_offsets_immediately():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)

  assert _toyota_press(ctrl, 1.0) == SLIGHT_RIGHT_OFFSET
  assert _toyota_press(ctrl, 1.4) == FAR_RIGHT_OFFSET
  assert _toyota_press(ctrl, 1.8) == SLIGHT_LEFT_OFFSET
  assert _toyota_press(ctrl, 2.2) == FAR_LEFT_OFFSET
  assert _toyota_press(ctrl, 2.6) == CENTER_OFFSET


def test_initial_offset_snaps_to_center_on_first_tap():
  ctrl = ToyotaLaneOffsetController(SLIGHT_RIGHT_OFFSET)
  assert _toyota_press(ctrl, 1.0) == CENTER_OFFSET
  assert _toyota_press(ctrl, 1.4) == SLIGHT_RIGHT_OFFSET


def test_idle_timeout_snaps_back_to_center_on_next_tap():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)
  assert _toyota_press(ctrl, 1.0) == SLIGHT_RIGHT_OFFSET
  assert _toyota_press(ctrl, 1.4) == FAR_RIGHT_OFFSET
  # After sitting idle past IDLE_RESET_S, next tap snaps straight to Center.
  assert _toyota_press(ctrl, 1.4 + IDLE_RESET_S + 0.1) == CENTER_OFFSET
  # Subsequent tap within window advances to Slight Right.
  assert _toyota_press(ctrl, 1.4 + IDLE_RESET_S + 0.5) == SLIGHT_RIGHT_OFFSET


def test_bounce_guard_ignores_chatter_within_50ms():
  ctrl = ToyotaLaneOffsetController(CENTER_OFFSET)
  assert _toyota_press(ctrl, 1.0) == SLIGHT_RIGHT_OFFSET
  assert _toyota_press(ctrl, 1.0 + BOUNCE_GUARD_S - 0.02) is None
  assert ctrl.current_offset == SLIGHT_RIGHT_OFFSET
  assert _toyota_press(ctrl, 1.4) == FAR_RIGHT_OFFSET
