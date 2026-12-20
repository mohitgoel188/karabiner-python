# FILE: src/rules/firefox.py
"""Firefox-scoped fixes for chords the browser never delivers to web content.

Firefox on macOS consumes ⌘+Escape before it reaches the page: a capture-phase
`keydown` listener on `window` sees no event at all (verified with a probe page --
⌃+Escape logs, ⌘+Escape logs nothing). That makes the chord unusable by any web app,
marimo's `command.vimEnterCommandMode` included.

Karabiner sits below Cocoa's event handling, so rewriting the chord here is the only
layer that can fix it. Nothing is lost: ⌘+Escape has no native Firefox binding, so the
rewrite cannot shadow an existing shortcut.
"""

# Stable release plus Developer Edition and Nightly, which ship distinct bundle ids.
_FIREFOX_BUNDLE_IDS: list[str] = [
    "^org\\.mozilla\\.firefox$",
    "^org\\.mozilla\\.firefoxdeveloperedition$",
    "^org\\.mozilla\\.nightly$",
]


def _firefox_frontmost_if() -> list[dict]:
    """frontmost_application_if condition matching any Firefox channel."""
    return [
        {
            "type": "frontmost_application_if",
            "bundle_identifiers": list(_FIREFOX_BUNDLE_IDS),
        }
    ]


def build_firefox_cmd_escape_rule(marker: str) -> dict:
    """Rewrite ⌘+Escape -> ⌃+Escape in Firefox so web apps can see the chord.

    ``command`` (not ``left_command``) so the right Command key cannot slip through,
    matching the convention in pycharm.py. The ``to`` event is posted downstream and is
    never re-fed into the manipulator list, so there is no loop risk.
    """
    return {
        "description": (
            f"{marker}: Firefox ⌘+Escape -> ⌃+Escape "
            "(Firefox/macOS never delivers ⌘+Escape to page content)"
        ),
        "manipulators": [
            {
                "type": "basic",
                "from": {
                    "key_code": "escape",
                    "modifiers": {"mandatory": ["command"]},
                },
                "to": [{"key_code": "escape", "modifiers": ["left_control"]}],
                "conditions": _firefox_frontmost_if(),
            },
        ],
    }
