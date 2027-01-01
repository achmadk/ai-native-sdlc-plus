# Spec: Claude Code plugin packaging

Lane: Standard
Author: Achmad Kurnianto
Status: approved
Approved-by: Achmad Kurnianto (@achmadk) (2027-01-01)

## Intent
Claude Code users can install the skills and set up the gate runtime from this repository as a plugin.

## Out of scope
No Claude Code hooks, agents or MCP servers, no directory submission, and no change to lane rules or the installer.

## Acceptance criteria
- AC1: the repository is a plugin served by its own marketplace | pass: the marketplace lists ai-native-sdlc-plus with source "./" and the manifest name matches
- AC2: a command previews then installs the runtime from the plugin copy | pass: the preview leaves the project unchanged and the install writes .sdlc-install.json
- AC3: status and update run from the plugin copy | pass: both exit 0 after a fresh install
- AC4: plugin packaging files stay out of target projects | pass: the install manifest has no destination under .claude-plugin/ or commands/

## Constraints
Python standard library only. Commands that write files can be started only by the user. Existing skills are unchanged.

## Test expectations
- AC1 -> tests/test_claude_plugin.py::test_marketplace_serves_this_repository | fails-before: no marketplace file exists
- AC2 -> tests/test_claude_plugin.py::test_preview_then_install_status_and_update | fails-before: no init command exists
- AC3 -> tests/test_claude_plugin.py::test_preview_then_install_status_and_update | fails-before: no status or update command exists
- AC4 -> tests/test_claude_plugin.py::test_plugin_files_are_not_copied_into_target_projects | fails-before: manual: regression guard, already true before the change

## Assumptions and open questions
The manifest has no version while 0.4.0 is unreleased, so every commit reaches users as an update. Confirm before release.

## Plan
Add .claude-plugin/plugin.json and marketplace.json with the repository root as the plugin, plus init, update and status commands that call scripts/sdlc.py under CLAUDE_PLUGIN_ROOT.
