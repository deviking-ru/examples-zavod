import flet as ft
import flet.canvas as canv
from flet_route import Routing, path

from views.kulman import Kulman
from flet.core.canvas.line import Line
from flet.core.colors import Colors
from flet.core.icons import Icons

from controllers.drawarea import (
    canvas_on_hover_event,
    canvas_click_event,
    canvas_double_click_event,
)

from utils.views import show_snackbar
from utils.core import create_uuid


__all__=[
    'ft',
    'path',
    'Routing',
    'canv',
    'Line',
    'Colors',
    'Icons',
    
    'create_uuid',
    'show_snackbar',
    
    'canvas_on_hover_event',
    'canvas_click_event',
    'canvas_double_click_event',
    
    'Kulman',
    ]