#!/usr/bin/env python3
"""PreToolUse and PostToolUse hook for the Paper MCP tools.

The designs are split across several Paper files, and "Where the designs are" in
requirements/README.md says which file and page holds each use case. Before a Paper call,
this blocks any file the map doesn't list as live (the retired file, a stray copy, or a new
file that hasn't been added to the map yet). After Claude first changes a Paper file in a
session, and after every change to pages or files, it reminds Claude to update the map and
the Design lines, and to clear away redundant drawings, so development builds from the latest design.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIREMENTS = Path(os.environ.get("PAPER_HOOK_REQUIREMENTS", ROOT / "requirements"))
STATE = Path(os.environ.get("PAPER_HOOK_STATE", Path(tempfile.gettempdir()) / "design-map-hook"))
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_tracker import read_design_map  # noqa: E402

PREFIX = "mcp__paper__"
READS = {"get_basic_info", "get_children", "get_computed_styles", "get_fill_image", "get_font_family_info",
         "get_guide", "get_jsx", "get_jsx_component", "export_jsx", "export_jsx_component", "get_node_info", "get_screenshot", "get_selection", "get_tokens",
         "get_tree_summary", "find_nodes", "list_resources", "list_comment_threads", "get_comment_thread",
         "list_comment_thread_authors", "open_file", "export", "export_combined_pdf", "finish_working_on_nodes"}
STRUCTURE = {"create_page", "update_pages", "arrange_pages"}
FILES = {"archive_resources", "unarchive_resources", "rename_resource", "move_resources", "create_folder"}
MAP = 'requirements/README.md, "Where the designs are"'


def before(tool_input, live):
    file_id = tool_input.get("fileId")
    if not file_id or file_id in live.values():
        return None
    return {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": (
        f"{file_id} isn't a live Paper file in {MAP}. Build only from the file and page the map gives "
        f"(live: {', '.join(f'{name} {fid}' for name, fid in live.items())}). If this is a new file for "
        "new designs, add it to the map's live files table first.")}


def after(tool, tool_input, live, session):
    if tool in READS:
        return None
    names = {fid: name for name, fid in live.items()}
    file_id = tool_input.get("fileId")
    if tool == "create_file":
        message = (f"You made a new Paper file. Add it to the live files table in {MAP} (name and file ID) "
                   "before working in it, and map each use case you design there to its page.")
    elif tool in FILES:
        message = (f"You archived, restored, renamed or moved Paper files. Keep the live files table in {MAP} "
                   "in step (names and file IDs; a retired file goes in the Retired line), and the map's rows "
                   "for any use case whose file changed.")
    elif not file_id:
        return None
    elif tool in STRUCTURE:
        message = (f'You changed the pages in Paper file "{names.get(file_id, file_id)}". Keep {MAP} in step: '
                   "each use case's file and page (new pages, renamed or moved ones), and the Design lines "
                   "that name them. Then run scripts/requirements_tracker.py check.")
    else:
        marker = STATE / f"{session}-{file_id}"
        if marker.exists():
            return None
        STATE.mkdir(parents=True, exist_ok=True)
        marker.touch()
        message = (f'You changed Paper file "{names.get(file_id, file_id)}". Before you finish this piece of work, '
                   f"keep the requirements in step with the design: {MAP} (the use case's file and page, "
                   "for new or moved designs), and the Design line of each use case or story you designed "
                   "(what changed, and whether the user approved it). Move any drawing this change makes "
                   'redundant to the page "Old drawings · not used". Then run '
                   "scripts/requirements_tracker.py sync and check.")
    return {"hookEventName": "PostToolUse", "additionalContext": message}


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    if not tool.startswith(PREFIX):
        return
    design_map = read_design_map(REQUIREMENTS) if REQUIREMENTS.is_dir() else None
    if design_map is None:
        return
    live = design_map[0]
    tool_input = data.get("tool_input") or {}
    if data.get("hook_event_name") == "PreToolUse":
        out = before(tool_input, live)
    else:
        out = after(tool[len(PREFIX):], tool_input, live, data.get("session_id", "session"))
    if out:
        json.dump({"hookSpecificOutput": out}, sys.stdout)


if __name__ == "__main__":
    main()
