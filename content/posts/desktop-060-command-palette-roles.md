+++
title = "How roles change autocomplete and search in Terraphim Desktop 0.6.0"
description = "Create and switch personal roles from the command palette, then compare what Engineering and Operations suggest and find in the same handover."
date = 2026-11-30
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge-graph", "Omarchy", "macOS"]
[extra]
toc = true
social_image = "/demos/desktop-v060/poster.jpg"
+++

Who owns the rollback in Friday’s handover? Engineering needs the person who can restore the build. Operations needs the person who will update the on-call team. In Desktop 0.6.0 you can create both roles from the command palette. The film follows one draft through the switch, then shows how the same keystrokes and search words bring up each team’s vocabulary.

<video controls playsinline preload="metadata" aria-label="Create and switch roles, then compare autocomplete suggestions and active-role search results" poster="/demos/desktop-v060/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v060/terraphim-desktop-v0.6.0.mp4" type="video/mp4">
  <track kind="captions" src="/demos/desktop-v060/captions.vtt" srclang="en" label="English">
  <a href="/demos/desktop-v060/terraphim-desktop-v0.6.0.mp4">Watch the narrated walkthrough</a>.
</video>

The two role definitions appear at **0:49**. Watch the autocomplete comparison from **0:56** and the search comparison from **1:13**.

The film uses the Vera synthetic voice from Kyutai Pocket TTS, based on VCTK speaker p229 and enhanced by ai-coustics. [Voice credits](https://huggingface.co/kyutai/tts-voices) · [Speech model](https://huggingface.co/kyutai/pocket-tts) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

## Try it in your own draft

1. Open a document and type a line you’ll recognise. Open the command palette with **⌘K** on macOS or **Ctrl+K** on Omarchy. **More tools** in the toolbar opens the same palette.
2. Choose **Create new role** and type **Engineering**. Select **Create role**, as shown in the video, or press **Enter**. The toolbar now reads **Engineering**. Repeat the command to create **Operations**.
3. Open the palette and choose **Switch role**. Type **Eng** to filter the list, then press **Enter** to select Engineering.
4. To switch directly, open the palette, type **Use Operations role** and press **Enter**. Look at the toolbar and the line you typed. The role has changed and your draft is still there.

## Compare autocomplete and role search

Desktop uses the `terraphim-gpui-editor` helper to read the roles’ Markdown files. If this is your first knowledge graph, install the helper and make it available to the desktop session before trying the comparison. [Helper setup for v0.6.0](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/src/tag/v0.6.0/README.md)

A new personal role starts empty. To reproduce the film, switch to **Engineering**, choose **Copy role folder** from the palette and save the following as `rollback-lead.md` in that folder.

```markdown
# Rollback lead

synonyms:: rollback lead, build owner

The rollback lead restores the previous build.
```

Switch to **Operations** and use **Copy role folder** again. Save this record as `rollback-coordinator.md` in the Operations folder.

```markdown
# Rollback coordinator

synonyms:: rollback coordinator, incident owner

The rollback coordinator updates the on-call team.
```

Choose **Reload knowledge graph** after adding a record to the active role. Now try both comparisons in the same document.

1. **Autocomplete.** In Engineering, type `roll` on a fresh line in **Document** and press **Tab**. Desktop inserts *rollback lead*. Switch to Operations and try `roll` again. This time Tab inserts *rollback coordinator*.
2. **Search.** Switch back to Engineering. In **Document**, choose **Explore this line** → **Search these words**. Enter `rollback`, select **Active role** and run **Search**. Choose **List**. The Engineering passage reads “The rollback lead restores the previous build.” Switch to Operations and repeat the search. The same query returns “The rollback coordinator updates the on-call team.”

**Active role** searches the selected role’s definitions, including their names, synonyms and notes. **This page** searches the text of the open document. [Try editing a role’s synonyms](@/posts/change-desktop-knowledge-role.md#teach-operations-a-new-synonym)

To see how three roles interpret the same release decision, try the [Engineer, Architect and Operator workshops](@/posts/role-workshops.md).

## Get Desktop 0.6.0

We verified role creation, switching with an unsaved draft, and restoring the selected role after relaunch in the packaged macOS and Omarchy apps. Members can sign in for the notarised Apple silicon app, the x86-64 Omarchy package and their checksums. [Download Desktop 0.6.0 for members](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.6.0)
