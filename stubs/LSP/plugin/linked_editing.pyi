import sublime
import sublime_plugin
from .core.aio import run_on_main_thread as run_on_main_thread
from .core.constants import (
    ChangeEventAction as ChangeEventAction,
    LINKED_EDITING_SCOPE as LINKED_EDITING_SCOPE,
    RegionKey as RegionKey,
)
from .core.logging import debug as debug
from .core.protocol import Error as Error, Request as Request
from .core.sessions import Session as Session
from .core.settings import userprefs as userprefs
from .core.views import text_document_position_params as text_document_position_params
import re

DEFAULT_WORD_PATTERN: re.Pattern[str]

def track_change(
    ranges: list[tuple[int, int]], start: int, end: int, delta: int, touched: set[int]
) -> bool:
    """
    Update the ranges in place for a change that replaces the text from `start` to `end`.

    Each range is classified by where the change is relative to it. With the range `<div>` from 1 to 4:

    - Before: the change ends before the range starts, so the whole range moves. A deletion or replacement that ends
      exactly at the start of the range is also before it, for example deleting `<` from 0 to 1.
    - After: the change starts after the range ends, so the range doesn't move. A deletion or replacement that starts
      exactly at the end of the range is also after it, for example deleting `>` from 4 to 5.
    - Inside: the change is within the range, so the end of the range moves and the range is marked as touched. An
      insertion exactly at the start or end of the range is inside of it, so that typing at either end of a tag name
      grows the range. This is the reason why the ranges are not tracked with `View.add_regions`.
    - Anything else partially overlaps the range, for example selecting `<di` and typing over it. Linked editing can't
      continue then, because it's unclear what the new range should be.

    :param      delta:    The change in length of the text, which positions at or after `end` move by.
    :param      touched:  The indices of the ranges that the change is inside of are added to this set.

    :returns:   `False` if the change partially overlaps a range, in which case the ranges are only partially updated
                and must not be used anymore.
    """

class LinkedEditing:
    """
    Tracks the linked editing ranges of a view and mirrors edits made in one of the ranges into the other ranges.

    The ranges are tracked manually from the text changes instead of with `View.add_regions`, because regions added
    that way don't grow when text is inserted at their boundaries.

    All edits made while linked editing is active, including the mirrored edits, are glued into a single undo group,
    so that undo restores all ranges at once, and typing a word is undone in one step like in regular typing. The undo
    groups are marked when linked editing starts, and glued when it stops, before an undo or redo, and before saving.
    This uses the undocumented built-in commands `mark_undo_groups_for_gluing`, `glue_marked_undo_groups` and
    `unmark_undo_groups_for_gluing`, which are also used by the Vintage package that ships with Sublime Text.

    A response is ignored if the view changed after the request was sent, because its ranges may not match the view
    anymore. The edits that caused this trigger a new request.

    Unless noted otherwise, the methods of this class must be called on the main thread.
    """
    def __init__(self, view: sublime.View) -> None: ...
    def is_active(self) -> bool:
        """Whether there are linked editing ranges. Safe to call from any thread."""
    def contains(self, point: int) -> bool:
        """Whether the point is inside of or at the boundary of a linked editing range. Safe to call from any thread."""
    def contains_selection(self) -> bool:
        """Whether all selections of the view are inside of the linked editing ranges. Safe to call from any thread."""
    @property
    def ranges(self) -> tuple[sublime.Region, ...]: ...
    def clear(self, *, commit_undo: bool = True) -> None:
        """
        Stop linked editing.

        :param      commit_undo:  Whether to make the edits made while linked editing was active one undo step. Must
                                  be `False` after an undo or redo, because the marked undo groups were undone.
        """
    def commit_undo_group(self) -> None:
        """Make the edits made so far one undo step, and collect later edits into a new undo step."""
    def on_selection_modified(self) -> None:
        """Stop linked editing if a caret left the ranges, or start a new undo group if the caret moved within them."""
    async def request(self, session: Session, point: int, version: int) -> None:
        """
        Request the linked editing ranges at the given point. Must be called on the asyncio thread.

        :param      version:  The change count of the view that the request is for. The response is ignored if the
                              view changed since then.
        """
    def on_text_changed(
        self, changes: list[sublime.TextChange], action: ChangeEventAction
    ) -> None:
        """Update the linked editing ranges for the given changes and schedule mirroring of the edits."""

class LspApplyLinkedEditsCommand(sublime_plugin.TextCommand):
    """Internal command that replaces the given regions with the same text."""
    def run(
        self, edit: sublime.Edit, regions: list[tuple[int, int]], text: str
    ) -> None: ...
