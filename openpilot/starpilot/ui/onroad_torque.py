"""Shared StarPilot torque bar with caller-qualified utilization."""

import time
from openpilot.starpilot.ui.raylib import rl

from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.starpilot.ui.blendful_renderer import BlendfulUI
from openpilot.starpilot.ui.onroad_state import OnroadState
from openpilot.starpilot.ui.onroad_customization import COMPACT_TORQUE_SHIFT, offset as widget_offset, placement
from openpilot.starpilot.ui.onroad_torque_draw import TorqueBarPainter, arc_scale
from openpilot.starpilot.ui.onroad_torque_geometry import CAP_RADIUS, LARGE_CAP_RADIUS


class TorqueBarWidget:
  def __init__(self):
    self._torque_filter = FirstOrderFilter(0.0, 0.1, 1 / 60)
    self._alpha_filter = FirstOrderFilter(0.0, 0.1, 1 / 60)
    self._blendful_ui = BlendfulUI()
    self._drive_frame = None
    self._demand_only = False
    self._last_ok = None
    self._last_utilization = 0.0
    self._painter = TorqueBarPainter()

  def prepare(self) -> None:
    self._painter.prepare()

  def render(self, rect: rl.Rectangle, state: OnroadState, screen_width: float) -> None:
    drive_frame = getattr(state, 'torque_drive_frame', None)
    available = bool(state.lateral_active and getattr(state, 'torque_source_available', True))
    # The unavailable placeholder reports torque_is_demand=False, so only compare the source kind while available.
    if drive_frame != self._drive_frame or (available and state.torque_is_demand != self._demand_only):
      self._torque_filter.x = self._alpha_filter.x = 0.0
      self._drive_frame = drive_frame
      self._last_ok = None
      if available:
        self._demand_only = state.torque_is_demand
    # Projected canvases use Large UI placements even when their width is 1860.
    profile = 'large' if screen_width >= 1860 else 'compact'
    enabled = placement(state.customization, profile, 'torque_bar')['enabled']
    now = time.monotonic()
    if available:
      self._last_ok = now
      self._last_utilization = max(-1.0, min(1.0, state.torque_utilization))
    elif self._last_ok is None or now - self._last_ok > 0.5:
      # Display only: hold through a UI frame that saw a stale input (the bar blinked at a stop), hide after 0.5 s.
      self._last_ok = None
      self._torque_filter.x = 0.0
      self._alpha_filter.x = 0.0
      return
    utilization = self._last_utilization
    torque = self._torque_filter.update(utilization)
    alpha = self._alpha_filter.update(1.0)
    if not enabled:
      return
    cap_radius = LARGE_CAP_RADIUS if screen_width == 2160 else CAP_RADIUS
    dx, dy = widget_offset(state.customization, profile, 'torque_bar')
    if profile == 'compact':
      # Operation Redshift keeps the original painter bounds. Saved placements are absolute.
      dx += COMPACT_TORQUE_SHIFT
    applied = 0.0
    lateral_active = bool(state.lateral_active)
    if 'starpilotLateralState' in ui_state.sm.seen and ui_state.sm.alive['starpilotLateralState']:
      lc = ui_state.sm['starpilotLateralState'].laneCentering
      applied = float(lc.appliedCorrection)
    v_ego = float(ui_state.sm['carState'].vEgo) if ui_state.sm.seen['carState'] else 0.0
    self._blendful_ui.update(v_ego, applied, lateral_active, time.monotonic())
    scale = arc_scale(rect.width, rect.height, screen_width)
    if state.horizon_layout and profile == 'large' and not (dx or dy):
      if self._painter.software_renderer:
        horizon_scale = .82
        x = state.viewport_width / 2 - 7 - horizon_scale * (rect.x + rect.width / 2)
        y = 900 + horizon_scale * (-rect.y - rect.height + 155)
        self._painter.render(rect, torque, alpha, screen_width, cap_radius, transform=(horizon_scale, x, y))
        return
      rl.rl_push_matrix()
      try:
        rl.rl_translatef(state.viewport_width / 2 - 7, 900, 0)
        rl.rl_scalef(.82, .82, 1)
        rl.rl_translatef(-rect.x - rect.width / 2, -rect.y - rect.height + 155, 0)
        self._painter.render(rect, torque, alpha, screen_width, cap_radius, (0, 0))
        self._blendful_ui.draw_torque_gauge(rect, fade=alpha, scale=scale, offset=(0, 0))
      finally:
        rl.rl_pop_matrix()
    else:
      offset = (dx, dy - 6 if profile == 'compact' else dy)
      self._painter.render(rect, torque, alpha, screen_width, cap_radius, offset)
      self._blendful_ui.draw_torque_gauge(rect, fade=alpha, scale=scale, offset=offset)


  def close(self) -> None:
    self._painter.close()
