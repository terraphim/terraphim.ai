+++
title = "Two roles, one handover: change the vocabulary in Terraphim Desktop"
description = "Find the role switcher, edit a knowledge-graph node and see a new synonym appear in alternatives, role search and autocomplete."
date = 2026-11-30
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "knowledge-graph", "desktop", "checklists"]
[extra]
toc = true
+++

The checklist says “Identify the rollback owner”. Engineering calls that person the *rollback lead*. Operations calls them the *incident coordinator*. You can give both teams the same Markdown file and let each team use its own names.

## Make the role buttons appear

With Desktop and its Markdown knowledge-graph helper installed, download the example and unzip it under your home directory. Open a terminal in the extracted `role-switching` folder and run `git init`. Desktop looks for `.terraphim/config.json` at the nearest Git repository root when you open a Markdown file. The example includes that hidden folder and both role dictionaries. [Download the handover and both roles (ZIP)](/demos/desktop-v050/role-switching.zip)

1. Press **⌘O** on macOS or **Ctrl+O** on Linux, then open the extracted `handover.md`.
2. In the **Document** toolbar, choose **Operations**. If a trail sheet is open, choose **Page tools** to reveal the role buttons.
3. To switch from the keyboard, press **⌘K** or **Ctrl+K**, type **Use Engineering role** and press **Enter**. Your checklist stays open.

![The Document toolbar with Engineering selected and the Operations button immediately to its right, above the Friday handover checklist.](/demos/desktop-v050/role-toolbar.png)

The toolbar shows role names when at least two roles are available. If you only see the editor controls, check that you opened the copy inside the repository you initialised, including its hidden `.terraphim` folder.

## Teach Operations a new synonym

Switch back to **Operations**. Place the caret inside *rollback owner* and choose **Show graph**. Double-click the **Rollback owner** node to select it, then choose **Edit Alternatives** to open its Markdown record. Keep the existing synonyms, add *recovery captain* on a new line, and choose **Save synonyms**.

Three places let you check the change yourself.

- **Alternatives.** With the caret inside the term, choose **Next alternative** to cycle through the names, including *recovery captain*. This changes the wording in the draft.
- **Autocomplete.** Start a fresh line and type *reco*. Select *recovery captain* from the suggestions to insert it.
- **Role search.** Open the knowledge trail for the checklist line and choose **Search these words**. Enter *recovery captain*, select **Active role** and press **Search**. The matching concept is **Rollback owner**. Searching the text of a folder is a separate action that looks for passages in files.

Switch back to **Engineering** and try the same prefix. Engineering still knows *rollback lead*. You can inspect the saved change in `.terraphim/operations/rollback-owner.md` and decide whether to commit it for the rest of the team.

Watch the role change in the release film, or follow the earlier walkthrough to explore matching files with the treemap and return to your checklist with a citation. [Watch the Desktop 0.5.0 film](@/posts/desktop-050-macos-omarchy.md) · [Follow the checklist into its evidence](@/posts/desktop-knowledge-trail.md)
