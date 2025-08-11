from colorist import ColorRGB

from cursor_mgr import CursorMgr
from custom_logging import debug_log
from emitter_token import EmitterTokenBase
from map_items.creature import Creature
from state_selectors.map_item_selectors import (
    get_map_items_by_type,
    get_static_map_items,
)
from user_input_handler import AppMode
from utils import CharMap, nonethrows
from world_state import State
from world_types import Terrain

from .app_canvas import AppCanvas

water = ColorRGB(70, 130, 180)
grass = ColorRGB(70, 180, 130)


class Renderer:
    def __init__(self, state: State):
        self.state = state
        self._token_ring = EmitterTokenBase()
        self.init()

    def init(self):
        self.nothing_rendered = True
        self._token_ring.unlisten()
        self._token_ring = EmitterTokenBase()
        self._token_ring.absorb_multiple(
            [
                self.state.clock.on_rerender_for_user_input(
                    self.render_with_updates,
                ),
                self.state.clock.on_quarter_tick(
                    self.render,
                    True,  # with_args
                ),
                self.state.clock.on_tick(self.prepare_for_new_state),
            ]
        )

        self._prev_canvas = None
        self._next_canvas = self.build_empty_canvas()

        # Print a bunch of new lines to create empty space for our render.
        self._cursor = CursorMgr()
        self._cursor.print_lns(self._next_canvas.get_height())

        # Hard render everything the first time.
        char_map = self._next_canvas.get_canvas(0)
        self._render_char_map(char_map, None)

    def render_with_updates(self, timestep):
        self.prepare_for_new_state()
        self.render(timestep)

    def render(self, timestep):
        canvas = self.get_canvas()
        old_char_map = self._last_rendered
        new_char_map = (
            canvas.get_canvas(0) if timestep % 0.5 < 0.25 else canvas.get_canvas(1)
        )

        self._render_char_map(new_char_map, old_char_map)

    def _render_char_map(self, new_char_map: CharMap, old_char_map: CharMap | None):
        for jj in range(0, len(new_char_map)):
            render_row = new_char_map[jj]
            for ii in range(0, len(render_row)):
                render_char = render_row[ii]
                if old_char_map is not None and render_char == old_char_map[jj][ii]:
                    continue
                self._cursor.print_at(ii + 1, jj + 1, render_char)
        self._cursor.flush()
        self._last_rendered = new_char_map

    def get_canvas(self) -> AppCanvas:
        if self._next_canvas is None:
            return self.build_canvas()
        return nonethrows(self._next_canvas, "canvas_cache should be non-None.")

    def prepare_for_new_state(self):
        if self._next_canvas is not None:
            self._prev_canvas = self._next_canvas.duplicate()
            self._next_canvas = None

    def build_empty_canvas(self) -> AppCanvas:
        map = self.state.map
        return AppCanvas(
            map.get_width(),
            map.get_height(),
        )

    def build_canvas(self) -> AppCanvas:
        self._next_canvas = self.build_empty_canvas()
        self.render_status_bar()
        self.render_background()
        self.render_static_items()
        self.render_creature_overlay()
        if self.state.user_input.mode_state.mode == AppMode.INSPECT:
            self.render_inspect_cursor()
        self.render_right_panel()
        self.render_cmd_line()
        return self._next_canvas

    def render_status_bar(self):
        time_string = self.state.clock.get_real_timedate()
        temperature = self.state.weather.get_curr_temp()
        canvas = self.get_canvas().status_bar

        content = "{}    {}°C".format(time_string, temperature)
        canvas.render_string((0, 0), content)

    def render_background(self):
        map = self.state.map
        canvas = self.get_canvas().map
        for ii, row in enumerate(map.map):
            for jj, col in enumerate(row):
                colour = get_colour(col)
                char = get_char(col)
                canvas.set_cell(
                    (jj, ii),
                    f"{colour}{char}{colour.OFF}",
                )

    def render_static_items(self):
        items = get_static_map_items(self.state)
        canvas = self.get_canvas().map
        for item in items:
            canvas.render_char_map(
                item.get_loc(),
                item.render(),
            )

    def render_creature_overlay(self):
        canvas = self.get_canvas().map
        creatures = get_map_items_by_type(self.state, Creature)
        for creature in creatures.values():
            canvas.render_char_map(
                creature.get_loc(),
                creature.render(),
                [1],
            )

    def render_inspect_cursor(self):
        canvas = self.get_canvas().map
        canvas.render_char_map(
            self.state.inspect_mgr.get_loc(),
            [["O"]],
            [0, 1],
        )

    def render_right_panel(self):
        mode = self.state.user_input.mode_state.mode
        if mode == AppMode.RESOURCES:
            self.render_resources()
        elif mode == AppMode.JOBS:
            self.render_jobs()
        elif mode == AppMode.ACTIVITIES:
            self.render_activities()
        elif mode == AppMode.INSPECT:
            self.render_inspector()

    def render_resources(self):
        canvas = self.get_canvas().right_panel
        canvas.render_string(
            (0, -1),
            "RESOURCES",
        )

        resource_infos = self.state.storage.get_resource_info()
        for ii, ri in enumerate(resource_infos):
            canvas.render_string(
                (2, ii),
                ri["list_entry"],
            )

    def render_jobs(self):
        canvas = self.get_canvas().right_panel
        line_renderer = canvas.get_line_renderer((0, -1))
        lines = []
        lines.append("JOBS")

        jobs = self.get_jobs_content()
        for job in jobs:
            lines.append(
                "  " + job,
            )
        line_renderer.render_lines(lines)

    def render_activities(self):
        canvas = self.get_canvas().right_panel
        line_renderer = canvas.get_line_renderer((0, -1))
        lines = []
        lines.append("ACTIVITIES")

        activities = self.state.activities.get_activities()
        for creature, activity in activities.items():
            lines.append(
                "  %s ~ %s" % (creature.get_shortname(), activity),
            )
        lines.sort()
        line_renderer.render_lines(lines)

    def render_inspector(self):
        canvas = self.get_canvas().right_panel
        line_renderer = canvas.get_line_renderer((0, -1))
        lines = []
        lines.append("INSPECT")

        infos = self.state.inspect_mgr.get_info()

        lines.append(" World Info")
        for info in infos.world_info:
            lines.append(
                "  %s: %s" % info,
            )
        lines.append("")

        for info in infos.item_info:
            lines.append(
                " %s ~ %s" % (info.type, info.id),
            )
            if info.details is None:
                lines.extend(
                    [
                        "  No info available.",
                        "",
                    ]
                )
                continue
            for detail in info.details:
                lines.append(
                    "  %s: %s" % detail,
                )
            lines.append("")

        line_renderer.render_lines(lines)

    def get_jobs_content(self):
        jobs = self.state.jobs.get_jobs()
        jobs.sort(key=lambda job: job._priority)
        job_infos = []
        for job in jobs:
            assignee = job.get_assignee()
            assignee_str = ""
            if assignee is not None:
                assignee_str = assignee.get_shortname()
            job_infos.append(
                {
                    "name": job.get_job_name(),
                    "assignee": assignee_str,
                }
            )

        job_strs = []
        for job in job_infos:
            if job["assignee"] == "":
                job_strs.append("{}".format(job["name"]))
            else:
                job_strs.append("{} ~ {}".format(job["name"], job["assignee"]))
        return job_strs

    def render_cmd_line(self):
        canvas = self.get_canvas().cmd_bar
        user_input = self.state.user_input.current_input

        text = "> " + user_input
        canvas.render_string(
            (0, 0),
            text,
        )


def get_colour(terrain):
    if terrain == Terrain.GRASS:
        return grass
    elif terrain == Terrain.WATER:
        return water
    raise Exception()


def get_char(terrain):
    if terrain == Terrain.GRASS:
        return "~"
    elif terrain == Terrain.WATER:
        return "~"
