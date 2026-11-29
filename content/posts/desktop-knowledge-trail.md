+++
title = "Who can call the rollback? Following a checklist into the evidence"
description = "Follow a Markdown checklist into its source, teach a role a new synonym and run a command that returns JSON in Terraphim AI Desktop 0.2.0."
date = 2026-11-29

[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "knowledge-graph", "checklists", "desktop"]

[extra]
toc = true
social_image = "/demos/desktop-knowledge-trail/poster.jpg"
+++

“Identify the rollback owner” fits on one line. Ticking it takes more work. Who has the authority? Where did the team record the decision? And when the runbook says “rollback lead”, does it mean the same person?

Terraphim AI Desktop 0.2.0 lets you follow those questions from a Markdown checklist. Each answer opens in a sheet to the right. When you have the passage you need, you can return to the row that started the search.

<video controls playsinline preload="metadata" aria-label="Terraphim AI Desktop knowledge trail walkthrough" poster="/demos/desktop-knowledge-trail/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-knowledge-trail/terraphim-desktop.mp4" type="video/mp4">
  <track kind="captions" src="/demos/desktop-knowledge-trail/captions.vtt" srclang="en" label="English">
  <a href="/demos/desktop-knowledge-trail/terraphim-desktop.mp4">Download the MP4 walkthrough</a>.
</video>

The walkthrough uses synthetic narration from Kyutai Pocket TTS (CC BY 4.0) and the CC0 Javert voice. [Speech model](https://huggingface.co/kyutai/pocket-tts) · [Voice credits](https://huggingface.co/kyutai/tts-voices#voice-donations).

## Follow one line to its source

In the sample release handover, choose **Explore this line** beside *Identify the rollback owner*. The active role defines the rollback owner as the person authorised to initiate a rollback. That tells you what the term means. To discover who holds the responsibility, search the example’s evidence folder. Its handover note says, “The release lead is the rollback owner.”

Choose **Keep passage** to retain the source. **Return to page** takes you back to the checklist, where you can copy the citation and decide whether the evidence is enough to tick the row. Folder search and the knowledge graph work locally with their Terraphim helpers.

If several files match, open the evidence treemap. A larger file rectangle represents more matching passages. Move between rectangles with the arrow keys, press **Enter** to open a group and **U** to go up a level. This gives you a way to scan the distribution of evidence before reading an individual passage.

## Give the role another name

Suppose the operations team calls this person the *recovery captain*. Double-click the **Rollback owner** node in the alternatives graph, choose **Edit Alternatives**, add the phrase and save. You can now find the concept by the new phrase in role search, see it in autocomplete and cycle to it among the alternatives in the editor. The change belongs to the selected role, so another team can keep its own vocabulary.

## Ask a project command for JSON

A project can keep a command definition alongside its notes in `.terraphim/commands/`. Give the Markdown file a name and description in YAML frontmatter, then write the instruction in its body. For example, ask for the role “release engineer” and its supplied synonyms “release lead” and “deployment coordinator” as one raw JSON object. Here is the answer from a live run.

```json
{"role":"release engineer","synonyms":["release lead","deployment coordinator"]}
```

Open the command palette with **⌘K** on macOS or **Ctrl+K** on Linux, then select **Project commands**. You can inspect the definition file before pressing **Run command**. The model’s answer appears above your draft. **Copy output** takes the whole answer, including text outside the visible area, and **Done** returns to the draft. A configured project check that fails produces an error in the same panel.

The JSON is ordinary text. A downstream tool can parse it and validate its fields. Updating the role graph is a separate, explicit edit. Project commands use the model service you configure, so choose a trusted project and provider before running one.

The walkthrough is public. The macOS Apple silicon and Linux x86-64 GTK packages, matching command helpers and checksums are available to members of the private Desktop repository. [Open the v0.2.0 release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.2.0)
