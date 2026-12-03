+++
title = "A theme for each role in Terraphim Desktop v0.12.0"
description = "Give Engineer and Architect their own colours on macOS, or let an open Markdown note follow the active Omarchy theme."
date = 2026-12-03
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge graphs", "macOS", "Omarchy"]
[extra]
social_image = "/demos/desktop-v0120/poster.jpg"
+++

When you switch from Engineer to Architect, the words in your release note stay the same, but the knowledge graph behind them changes. Terraphim Desktop v0.12.0 lets you give each role its own colours. In the film, the same note turns from dark blue to cream as the role changes on macOS. On Omarchy, the Operator keeps working while the editor picks up a new system theme.

<video width="1280" height="800" controls playsinline preload="metadata" aria-label="Desktop v0.12.0 demo of role theme switching on macOS and a live theme change on Omarchy" poster="/demos/desktop-v0120/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v0120/role-themes.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-v0120/captions.vtt">
  <a href="/demos/desktop-v0120/role-themes.mp4">Download the narrated demo</a>.
</video>

<details>
<summary>Read the film transcript</summary>
<p><strong>macOS.</strong> On the Mac, I&#x27;m working as an engineer. Command K opens the command palette. I&#x27;ll set the theme for this role to Nord. The page turns a deep blue grey. For Architect, I&#x27;ll choose a light theme called Catppuccin Latte. Back in Engineer, Nord comes back too. Each role remembers the colour I chose.</p>
<p><strong>Omarchy.</strong> On Omarchy, Operator follows the system theme. Right now, that&#x27;s Tokyo Night. Watch the open note as I change the active theme to Catppuccin Latte. The page picks up the new colours straight away. I can carry on in the same note.</p>
</details>

## Give Engineer and Architect different colours

On macOS, press **⌘K** and choose **Use Terraphim Engineer role**. Open the palette again, choose **Set theme for current role…** and pick **Nord**. Now switch to **Terraphim Architect** and give it **Catppuccin Latte**. Switch back to Engineer and the same note returns to Nord. Desktop remembers both choices on this Mac when you quit and reopen it.

## Follow the Omarchy theme as it changes

On Omarchy, press **Ctrl+K**, choose **Set theme for current role…** and pick **Follow system**. In the film, Operator has a release checklist open in Tokyo Night. Running `omarchy-theme-set catppuccin-latte` changes the palette while that checklist is still on screen. The editor picks up the new colours while you work. A role with a named theme of its own keeps that palette the next time you switch to it.

If your project already defines a theme for a role, **Use role setting** restores that choice on your device.

The Apple silicon macOS app and x86-64 Omarchy package are available to Desktop members. [Get Terraphim Desktop](https://terraphim-skills.md/software/terraphim-desktop/) · [Open the members’ v0.12.0 release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.12.0)

Narrated with the synthetic Vera voice from Kyutai Pocket TTS using KevinAHM’s ONNX export. The reference recording is VCTK speaker p229, enhanced by ai-coustics. The model and original reference recording are licensed under CC BY 4.0. [Pocket TTS](https://huggingface.co/kyutai/pocket-tts) · [ONNX export](https://huggingface.co/KevinAHM/pocket-tts-onnx) · [Vera reference](https://huggingface.co/kyutai/tts-voices/tree/323332d33f997de8394f24a193e1a76df720e01a/vctk) · [VCTK](https://datashare.ed.ac.uk/handle/10283/3443) · [Licence](https://creativecommons.org/licenses/by/4.0/)
