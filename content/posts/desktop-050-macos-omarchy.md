+++
title = "Terraphim AI Desktop 0.5.0 comes to the Omarchy launcher"
description = "Install Terraphim AI Desktop on Omarchy or Apple silicon and watch two teams use their own vocabulary in the same Markdown handover."
date = 2026-11-30
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "Omarchy", "macOS"]
[extra]
toc = true
social_image = "/demos/desktop-v050/poster.jpg"
+++

Omarchy users can now install Terraphim AI Desktop with `pacman` and open it from the application launcher. The same release ships as a native Apple silicon app and a portable GTK archive for x86-64 Linux. All three include a small Markdown handover you can use to try the role switcher.

<video controls playsinline preload="metadata" aria-label="Walkthrough of roles and synonyms in Terraphim AI Desktop" poster="/demos/desktop-v050/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v050/terraphim-desktop-v0.5.0.mp4" type="video/mp4">
  <track kind="captions" src="/demos/desktop-v050/captions.vtt" srclang="en" label="English">
  <a href="/demos/desktop-v050/terraphim-desktop-v0.5.0.mp4">Download the walkthrough</a>.
</video>

The narration uses the Vera synthetic voice, derived from VCTK speaker p229 and enhanced by ai-coustics, with Kyutai Pocket TTS. The model and VCTK source use the [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/). [Voice credits](https://huggingface.co/kyutai/tts-voices) · [Speech model and licence](https://huggingface.co/kyutai/pocket-tts)

## Install on Omarchy

From the member release, download `terraphim-ai-desktop-0.5.0-1-x86_64.pkg.tar.zst` and `SHA256SUMS`. In your downloads directory, run the following commands. The first checks the files you downloaded against the release manifest. [Desktop 0.5.0 downloads](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.5.0)

```sh
sha256sum --check --ignore-missing SHA256SUMS
sudo pacman -U ./terraphim-ai-desktop-0.5.0-1-x86_64.pkg.tar.zst
```

Press **Super+Space** and search for **Terraphim AI Desktop** in the Omarchy launcher. Pacman tracks the executable, application entry and icon. You can remove them together with `sudo pacman -R terraphim-ai-desktop`.

## Install on macOS

Download `terraphim-ai-desktop-v0.5.0-macos-arm64.zip` from the same release. On an Apple silicon Mac, double-click the ZIP in Finder, move **Terraphim AI Desktop** into **Applications**, then open it. Use **⌘K** to bring up the editor commands.

For the knowledge-graph walkthrough, Desktop needs the separate `terraphim-gpui-editor` helper on its launch path. Members can follow the Finder environment setup in the release README. On Linux, make the helper available on the desktop session’s path. [Knowledge-graph helper source](https://git.terraphim.cloud/terraphim/terraphim-gpui-editor/src/commit/3d8b20abddaa4d109bc2e2692fd2946c95a73ff7) · [Helper setup for the released version](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/src/tag/v0.5.0/README.md)

## Open the handover

The sample gives Engineering and Operations a shared term, *rollback owner*, with a different synonym for each team. Open the checklist once, switch roles and see which words the editor recognises. The tutorial includes a public copy of the sample and the steps to edit it. [Try the two-role handover](@/posts/change-desktop-knowledge-role.md)
