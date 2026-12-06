import sublime
from ..protocol import (
    CodeAction as CodeAction,
    CodeActionKind as CodeActionKind,
    CodeActionTriggerKind,
    Command as Command,
    Diagnostic as Diagnostic,
    DiagnosticSeverity as DiagnosticSeverity,
    DiagnosticTag as DiagnosticTag,
    DocumentDiagnosticReport,
    DocumentLink,
    DocumentUri,
    FullDocumentDiagnosticReport,
    RelatedFullDocumentDiagnosticReport as RelatedFullDocumentDiagnosticReport,
    SemanticTokens as SemanticTokens,
    SemanticTokensDelta as SemanticTokensDelta,
    SemanticTokensDeltaParams as SemanticTokensDeltaParams,
    TextDocumentSyncKind,
    UnchangedDocumentDiagnosticReport,
)
from .api import AbstractPlugin as AbstractPlugin, LspPlugin as LspPlugin
from .code_lens import (
    CodeLensCache as CodeLensCache,
    LspToggleCodeLensesCommand as LspToggleCodeLensesCommand,
)
from .core.aio import TaskContainer as TaskContainer
from .core.constants import (
    AUTO_CLOSE_BRACKETS as AUTO_CLOSE_BRACKETS,
    AfterChange as AfterChange,
    CODE_LENS_ANNOTATION_SCOPE as CODE_LENS_ANNOTATION_SCOPE,
    ChangeEventAction as ChangeEventAction,
    DIAGNOSTIC_TAG_SCOPES as DIAGNOSTIC_TAG_SCOPES,
    DOCUMENT_LINK_FLAGS as DOCUMENT_LINK_FLAGS,
    RegionKey as RegionKey,
    RequestFlags as RequestFlags,
    SEMANTIC_TOKENS_MAP as SEMANTIC_TOKENS_MAP,
    SEMANTIC_TOKEN_FLAGS as SEMANTIC_TOKEN_FLAGS,
    SUPPORTED_DIAGNOSTIC_TAGS as SUPPORTED_DIAGNOSTIC_TAGS,
)
from .core.edit import apply_text_edits as apply_text_edits
from .core.logging import debug as debug, exceptions_log as exceptions_log
from .core.promise import Promise as Promise
from .core.protocol import (
    Error as Error,
    Request as Request,
    ResolvedCodeLens as ResolvedCodeLens,
)
from .core.sessions import (
    RequestController as RequestController,
    Session as Session,
    SessionViewProtocol as SessionViewProtocol,
    is_diagnostic_server_cancellation_data as is_diagnostic_server_cancellation_data,
)
from .core.settings import userprefs as userprefs
from .core.type_converters import range_to_region as range_to_region
from .core.types import (
    Capabilities as Capabilities,
    DebouncerNonThreadSafe as DebouncerNonThreadSafe,
    FEATURES_TIMEOUT as FEATURES_TIMEOUT,
    SemanticToken as SemanticToken,
)
from .core.url import normalize_uri as normalize_uri
from .core.views import (
    DiagnosticSeverityData as DiagnosticSeverityData,
    MissingUriError as MissingUriError,
    diagnostic_severity as diagnostic_severity,
    did_change as did_change,
    did_close as did_close,
    did_open as did_open,
    did_save as did_save,
    document_color_params as document_color_params,
    entire_content_range as entire_content_range,
    first_selection_region as first_selection_region,
    formatting_options as formatting_options,
    lsp_color_to_phantom as lsp_color_to_phantom,
    region_to_range as region_to_range,
    text_document_identifier as text_document_identifier,
    text_document_position_params as text_document_position_params,
    will_save as will_save,
)
from .diagnostics import (
    DOCUMENT_DIAGNOSTICS_RETRIGGER_DELAY as DOCUMENT_DIAGNOSTICS_RETRIGGER_DELAY,
    DiagnosticsIdentifier as DiagnosticsIdentifier,
)
from .inlay_hint import inlay_hint_to_phantom as inlay_hint_to_phantom
from dataclasses import dataclass
from typing import Any
from typing_extensions import TypeGuard
from weakref import WeakSet

HUGE_FILE_SIZE: int

def is_full_document_diagnostic_report(
    diagnostic_report: FullDocumentDiagnosticReport | UnchangedDocumentDiagnosticReport,
) -> TypeGuard[FullDocumentDiagnosticReport]: ...
def is_related_full_document_diagnostic_report(
    diagnostic_report: DocumentDiagnosticReport,
) -> TypeGuard[RelatedFullDocumentDiagnosticReport]: ...

class PendingChanges:
    version: int
    changes: list[list[sublime.TextChange]]
    def __init__(self, version: int, changes: list[sublime.TextChange]) -> None: ...
    def update(self, version: int, changes: list[sublime.TextChange]) -> None: ...

@dataclass
class PendingDocumentDiagnosticRequest:
    version: int
    request: RequestController

class SemanticTokensData:
    data: list[int]
    result_id: str | None
    active_region_keys: set[int]
    tokens: list[SemanticToken]
    view_change_count: int
    pending_response: RequestController | None
    def __init__(self) -> None: ...
    def cancel(self) -> None: ...

class SessionBuffer(TaskContainer):
    """
    Holds state per session per buffer.

    It stores the URI, handles document synchronization for the buffer, and stores/receives diagnostics for the
    buffer. The diagnostics are then published further to the views attached to this buffer. It also maintains the
    dynamically registered capabilities applicable to this particular buffer.
    """

    opened: bool
    capabilities: Capabilities
    pending_refreshes: RequestFlags
    diagnostics_data_per_severity: dict[
        tuple[DiagnosticSeverity, bool], DiagnosticSeverityData
    ]
    diagnostics_flags: int
    supported_diagnostic_tags: set[DiagnosticTag]
    semantic_tokens: SemanticTokensData
    code_lens_annotation_color: str
    def __init__(
        self, session_view: SessionViewProtocol, buffer_id: int, uri: DocumentUri
    ) -> None: ...
    @property
    def session(self) -> Session: ...
    @property
    def session_views(self) -> WeakSet[SessionViewProtocol]: ...
    @property
    def diagnostics(self) -> list[tuple[Diagnostic, sublime.Region]]: ...
    @property
    def last_synced_version(self) -> int: ...
    def on_session_view_initialized(self, view: sublime.View) -> None: ...
    def get_uri(self) -> DocumentUri | None: ...
    def get_language_id(self) -> str | None: ...
    def get_view_in_group(self, group: int = -1) -> sublime.View: ...
    @property
    def language_id(self) -> str:
        """Deprecated: use get_language_id."""
    def add_session_view(self, sv: SessionViewProtocol) -> None: ...
    async def remove_session_view(self, sv: SessionViewProtocol) -> list[Exception]: ...
    def register_capability_async(
        self,
        registration_id: str,
        capability_path: str,
        registration_path: str,
        options: dict[str, Any],
        suppress_requests: bool,
    ) -> None: ...
    def unregister_capability_async(
        self, registration_id: str, capability_path: str, registration_path: str
    ) -> None: ...
    def get_capability(self, capability_path: str) -> Any | None: ...
    def has_capability(self, capability_path: str) -> bool: ...
    def text_sync_kind(self) -> TextDocumentSyncKind: ...
    def should_notify_did_open(self) -> bool: ...
    def should_notify_will_save(self) -> bool: ...
    def should_notify_did_save(self) -> tuple[bool, bool]: ...
    def should_notify_did_close(self) -> bool: ...
    def on_text_changed(
        self,
        view: sublime.View,
        change_count: int,
        changes: list[sublime.TextChange],
        action: ChangeEventAction,
    ) -> None: ...
    async def on_revert(self, view: sublime.View) -> None: ...
    on_reload = on_revert
    async def purge_changes(
        self, view: sublime.View, *, after_change: AfterChange = ...
    ) -> None:
        """
        Send the pending changes to the server.

        The changes are usually sent after the user stopped typing for `FEATURES_TIMEOUT`, but features that need the
        current text sooner, like linked editing, send them right away.

        :param      after_change:  What to do with the requests that follow a change, see `_on_after_change`. With
                                   `NOW` they are made right away, also for changes that were sent earlier with `DEFER`.
                                   With `DEFER` they are made by the next purge with `NOW`, at the latest after the user
                                   stopped typing. The requests would otherwise be made, and mostly cancelled again, on
                                   every key press. With `SKIP` they are not made, and requests that are still deferred
                                   are dropped.
        """
    async def on_pre_save(self, view: sublime.View) -> None: ...
    async def on_post_save(self, view: sublime.View, new_uri: DocumentUri) -> None: ...
    def on_userprefs_changed_async(self) -> None: ...
    def on_color_scheme_changed(self, view: sublime.View) -> None: ...
    def some_view(self) -> sublime.View | None: ...
    def set_pending_refresh(self, flags: RequestFlags) -> None:
        """
        Mark the request type(s) given by `flags` as pending for refresh. New requests according to the marked types
        will be sent the next time when a view of this SessionBuffer gets activated.
        """
    def clear_color_boxes_async(self) -> None: ...
    def get_document_link_at_point(
        self, view: sublime.View, point: int
    ) -> DocumentLink | None: ...
    def update_document_link(self, new_link: DocumentLink) -> None: ...
    async def do_document_diagnostic(
        self, view: sublime.View, version: int, *, forced_update: bool = False
    ) -> None: ...
    def on_diagnostics_async(
        self,
        raw_diagnostics: list[Diagnostic],
        version: int | None,
        visible_session_views: set[SessionViewProtocol],
    ) -> None: ...
    def has_latest_diagnostics(self) -> bool: ...
    async def do_semantic_tokens(
        self, view: sublime.View, only_viewport: bool = False
    ) -> None: ...
    def get_semantic_tokens(self) -> list[SemanticToken]: ...
    def clear_semantic_tokens_async(self) -> None: ...
    async def do_inlay_hints(self, view: sublime.View) -> None: ...
    def present_inlay_hints(self, phantoms: list[sublime.Phantom]) -> None: ...
    def remove_inlay_hint_phantom(self, phantom_uuid: str) -> None: ...
    def remove_all_inlay_hints(self) -> None: ...
    def request_code_actions_async(
        self,
        view: sublime.View,
        region: sublime.Region,
        diagnostics: list[Diagnostic],
        kinds: list[str | CodeActionKind] | None = None,
        trigger_kind: CodeActionTriggerKind = ...,
        *,
        progress: bool = False,
    ) -> Promise[list[Command | CodeAction] | Error | None]: ...
    async def request_code_actions(
        self,
        view: sublime.View,
        region: sublime.Region,
        diagnostics: list[Diagnostic],
        kinds: list[str | CodeActionKind] | None = None,
        trigger_kind: CodeActionTriggerKind = ...,
        *,
        progress: bool = False,
    ) -> list[Command | CodeAction] | Error | None: ...
    async def do_code_lenses(self, view: sublime.View) -> None: ...
    async def resolve_visible_code_lenses(self, view: sublime.View) -> None: ...
