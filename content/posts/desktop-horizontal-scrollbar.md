+++
title = "Why block 18 points back to block 9"
description = "Follow two links through a Markdown draft in the Terraphim Desktop alpha, then change their order by editing one evidence note."
date = 2026-12-14
draft = false

[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge graphs", "Markdown"]

[extra]
social_image = "/demos/desktop-horizontal-scrollbar/poster.jpg"
+++

Halfway through a field note, a writer has recorded how to choose an issue. Now she needs to check two things. Where did the action start? And where can someone see what happened to the task afterwards?

Searching for “Issue Picker” takes her back to the paragraph she already has in front of her. The two passages she needs use different words.

<video width="1920" height="1080" controls playsinline preload="metadata" poster="/demos/desktop-horizontal-scrollbar/poster.jpg" aria-label="Follow two links from Issue Picker in Terraphim Desktop" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-horizontal-scrollbar/scrollbar.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-horizontal-scrollbar/captions.vtt">
  <a href="/demos/desktop-horizontal-scrollbar/scrollbar.mp4">Download the narrated demo</a>
</video>

[Compare the screenshots interactively](/demos/desktop-horizontal-scrollbar/) · [Read the transcript](/demos/desktop-horizontal-scrollbar/transcript.md) · [Download the handover exercise](/demos/desktop-horizontal-scrollbar/release-handover.zip)

## Two ways out of the same paragraph

In the horizontal scrollbar alpha, the strip below the editor gives each top-level block one position. A heading gets a key. So does a paragraph. A list stays together, however many items it contains.

Drag to **18 of 32** in the sample. The marker lands on **Issue Picker**. Two labels appear beneath the strip.

- **9 · Slash Menu** takes you back to the passage about starting an action beside the text.
- **26 · Linked Tasks** takes you forward to the passage about checking the task’s status.

You can follow the first link, return to 18 and take the second. Turn off **Show links** and the marker stays put. Switch to Source and you can see why the draft still reads naturally. The trip left no new Markdown links behind.

![Issue Picker and its two destinations in the native editor](/demos/desktop-horizontal-scrollbar/issue-picker.png)

The [knowledge trail](https://terraphim.ai/posts/desktop-knowledge-trail/) lets you leave a page to inspect a definition or another source. Here the question is smaller. Which other paragraph on this page helps me understand the one I’m reading?

## Why does the earlier passage come first?

The numbers 9 and 26 tell you where the passages are. To understand their order under the strip, open the sample’s role folder.

The role defines three concepts and supplies three short evidence documents. Two documents mention Issue Picker and Slash Menu together, once in each order. One mentions Linked Tasks with Issue Picker.

The editor combines both directions of each relationship and keeps the higher rank. In this example both relationships score **1**. That leaves a tie, so the editor counts the distinct documents supporting each pair. Slash Menu has two. Linked Tasks has one. That is why Slash Menu comes first.

The distinction matters. Repeating a phrase in one note cannot turn that note into two independent documents. And if several destinations tie on both measures, the alpha leaves the arcs out. You can still navigate every block.

## Try it with a Friday handover

[Download the example](/demos/desktop-horizontal-scrollbar/release-handover.zip) and open its README. It contains a fictional checkout release, three concept definitions and three short notes. The handover sits outside the role folder so it cannot supply its own evidence.

At block **7**, Mina is the **Rollback Owner**. You can jump back to the **Rehearsal Log** at block **4**, or ahead to the **Checkout Monitor** at block **10**. The log comes first.

Now imagine the team changes its shift briefing. Quit Alpha and edit the last sentence in `role/briefing.md`. Keep the heading and the document marker. Replace “Review the Rehearsal Log with the Rollback Owner.” with this sentence.

> The Rollback Owner watches the Checkout Monitor.

Restart Alpha with the same role, open the same handover and return to block 7. The monitor now comes first. The two destinations have traded places under the strip. Their positions in the handover are still 4 and 10.

![The Rollback Owner’s two links before and after editing the briefing](/demos/desktop-horizontal-scrollbar/handover.png)

That is the useful property of keeping evidence separate from the draft. The evening shift can change what it pays attention to without rewriting Friday’s decision.

## About this preview

Terraphim AI Desktop v0.17.0-alpha.1 is a limited preview. It runs alongside the stable app on Apple silicon Macs with macOS 14 or later. It is ad hoc signed and has no Apple notarisation. Gatekeeper may prevent launch. Use a copy of your document. A jump in Preview can change the selection. In one repeat of the field-note exercise the marker showed block 2 after the jump to Linked Tasks. If the marker moves unexpectedly, drag back to the numbered block.

The film uses native macOS captures from the alpha source revision, edited for clarity, with synthetic narration and an animated pointer. The [32-block field note](/demos/desktop-horizontal-scrollbar/scrollbar-sample-v0.17.0-alpha.1.zip) is the sample shown in the film.
