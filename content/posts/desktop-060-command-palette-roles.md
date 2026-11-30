+++
title = "Create and switch roles from the command palette in Terraphim Desktop 0.6.0"
description = "Create two personal knowledge roles from an unsaved Markdown draft, then switch between them with ⌘K on macOS or Ctrl+K on Omarchy."
date = 2026-11-30
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge-graph", "Omarchy", "macOS"]
[extra]
toc = true
social_image = "/demos/desktop-v060/poster.jpg"
+++

You can now create a personal knowledge role while you’re writing, even in an untitled document. In this demo, a Friday handover needs a rollback owner. We create **Engineering** and **Operations**, then switch between them while the handover is still an unsaved draft. The role name in the toolbar shows which vocabulary Desktop is using.

<video controls playsinline preload="metadata" aria-label="Create and switch personal roles from the Terraphim Desktop command palette" poster="/demos/desktop-v060/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v060/terraphim-desktop-v0.6.0.mp4" type="video/mp4">
  <track kind="captions" src="/demos/desktop-v060/captions.vtt" srclang="en" label="English">
  <a href="/demos/desktop-v060/terraphim-desktop-v0.6.0.mp4">Watch the narrated walkthrough</a>.
</video>

The film uses the Vera synthetic voice from Kyutai Pocket TTS, based on VCTK speaker p229 and enhanced by ai-coustics. [Voice credits](https://huggingface.co/kyutai/tts-voices) · [Speech model](https://huggingface.co/kyutai/pocket-tts) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)

## Try it in your own draft

1. Open a document and type a line you’ll recognise. Open the command palette with **⌘K** on macOS or **Ctrl+K** on Omarchy. **More tools** in the toolbar opens the same palette.
2. Choose **Create new role** and type **Engineering**. Select **Create role**, as shown in the video, or press **Enter**. The toolbar now reads **Engineering**. Repeat the command to create **Operations**.
3. Open the palette and choose **Switch role**. Type **Eng** to filter the list, then press **Enter** to select Engineering.
4. To switch directly, open the palette, type **Use Operations role** and press **Enter**. Look at the toolbar and the line you typed. The role has changed and your draft is still there.

A personal role starts with an empty vocabulary and is available across documents on this device. With the role active, choose **Copy role folder** from the palette, open that folder and add your Markdown definitions. Choose **Reload knowledge graph** to use them. For a worked example of how each team can give *rollback owner* a different synonym, see the [two-role handover tutorial](@/posts/change-desktop-knowledge-role.md#teach-operations-a-new-synonym).

## Get Desktop 0.6.0

We verified role creation, switching with an unsaved draft, and restoring the selected role after relaunch in the packaged macOS and Omarchy apps. Members can sign in for the notarised Apple silicon app, the x86-64 Omarchy package and their checksums. [Download Desktop 0.6.0 for members](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.6.0)
