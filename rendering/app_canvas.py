from .multi_canvas import MultiCanvas

RIGHT_PANEL_WIDTH = 25


class AppCanvas(MultiCanvas):
    def __init__(self, map_width: int, map_height: int):
        # Add one row for the status bar at the top
        # Add another row for the command bar at the bottom
        height = map_height + 2
        width = map_width + RIGHT_PANEL_WIDTH
        super().__init__(width, height, 2)

        self.status_bar = self.render_box(
            0,  # x
            0,  # y
            width,
            1,  # height
            [0, 1],  # canvases
            False,  # no border
            False,  # no padding
        )
        self.map = self.render_box(
            0,  # x
            1,  # y
            map_width,
            map_height,
            [0, 1],
            False,  # no border
            False,  # no padding
        )
        self.right_panel = self.render_box(
            map_width,  # x
            1,  # y
            RIGHT_PANEL_WIDTH,
            map_height,
            [0, 1],
            True,  # has border
            True,  # has padding
        )
        self.cmd_bar = self.render_box(
            0,  # x
            map_height + 1,  # y
            width,
            1,
            [0, 1],
            False,  # has border
            False,  # has padding
        )
