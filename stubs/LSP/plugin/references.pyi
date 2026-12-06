from ..protocol import Location as Location
from .core.constants import RegionKey as RegionKey
from .core.protocol import (
    Error as Error,
    Request as Request,
    TextPosition as TextPosition,
)
from .core.registry import (
    LspTextCommand as LspTextCommand,
    get_position as get_position,
    windows as windows,
)
from .core.sessions import Session as Session
from .core.settings import userprefs as userprefs
from .core.type_converters import position_to_offset as position_to_offset
from .core.types import ClientConfig as ClientConfig
from .core.views import (
    get_file_lines as get_file_lines,
    get_symbol_kind_from_scope as get_symbol_kind_from_scope,
    get_uri_and_position_from_location as get_uri_and_position_from_location,
    text_document_position_params as text_document_position_params,
)
from .locationpicker import LocationPicker as LocationPicker
from typing import Literal

OutputMode = Literal["output_panel", "quick_panel"]

class LspSymbolReferencesCommand(LspTextCommand):
    capability: str
    cancel_previous_run: bool
    def is_enabled(
        self,
        event: dict | None = None,
        point: int | None = None,
        side_by_side: bool = False,
        force_group: bool = True,
        fallback: bool = False,
        group: int = -1,
        include_declaration: bool = False,
        output_mode: OutputMode | None = None,
    ) -> bool: ...
    def is_visible(
        self,
        event: dict | None = None,
        point: int | None = None,
        side_by_side: bool = False,
        force_group: bool = True,
        fallback: bool = False,
        group: int = -1,
        include_declaration: bool = False,
        output_mode: OutputMode | None = None,
    ) -> bool: ...
    async def run(
        self,
        event: dict | None = None,
        point: int | None = None,
        side_by_side: bool = False,
        force_group: bool = True,
        fallback: bool = False,
        group: int = -1,
        include_declaration: bool = False,
        output_mode: OutputMode | None = None,
    ) -> None: ...
