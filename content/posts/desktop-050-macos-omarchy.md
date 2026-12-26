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

Download the Omarchy package and `SHA256SUMS` from the Desktop download page. The film used v0.5.0; the download page carries the current release, so substitute your downloaded filenames in the commands below. The first checks the files you downloaded against the release manifest. [Desktop downloads](https://terraphim-skills.md/software/terraphim-desktop/)

```sh
sha256sum --check --ignore-missing SHA256SUMS
sudo pacman -U ./terraphim-ai-desktop-0.5.0-1-x86_64.pkg.tar.zst
```

Press **Super+Space** and search for **Terraphim AI Desktop** in the Omarchy launcher. Pacman tracks the executable, application entry and icon. You can remove them together with `sudo pacman -R terraphim-ai-desktop`.

## Install on macOS

Download the macOS Apple silicon ZIP from the same page. On an Apple silicon Mac, double-click the ZIP in Finder, move **Terraphim AI Desktop** into **Applications**, then open it. Use **⌘K** to bring up the editor commands.

For the knowledge-graph walkthrough, Desktop needs the separate `terraphim-gpui-editor` helper on its launch path. Follow the helper’s README to make it available on the desktop session’s path. [Knowledge-graph helper source and setup](https://github.com/terraphim/terraphim-gpui-editor) · [Desktop downloads](https://terraphim-skills.md/software/terraphim-desktop/)

## Open the handover

The sample gives Engineering and Operations a shared term, *rollback owner*, with a different synonym for each team. Open the checklist once, switch roles and see which words the editor recognises. The tutorial includes a public copy of the sample and the steps to edit it. [Try the two-role handover](@/posts/change-desktop-knowledge-role.md)
