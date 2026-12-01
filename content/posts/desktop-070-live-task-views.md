+++
title = "Live task views in Terraphim Desktop 0.7.0"
description = "Watch a call go from a Markdown meeting note to a daily planner, then see how Desktop brings linked issues from Gitea, GitHub and Linear into the same view."
date = 2026-12-01
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "Markdown", "checklists", "Omarchy", "macOS"]
[extra]
toc = true
social_image = "/demos/desktop-v070/poster.jpg"
+++

A meeting ends with two actions. You want the phone call on today’s list, but the conversation that explains it belongs in the meeting note. Terraphim Desktop 0.7.0 lets a Markdown page collect tasks from other notes. You can plan the call there and open the original passage when it’s time to pick up the phone.

<video controls playsinline preload="metadata" aria-label="A meeting task moves from an open checklist to Today and Someday in the macOS editor" poster="/demos/desktop-v070/poster.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v070/terraphim-desktop-live-task-views.mp4" type="video/mp4">
  <track kind="captions" src="/demos/desktop-v070/captions.vtt" srclang="en" label="English">
  <a href="/demos/desktop-v070/terraphim-desktop-live-task-views.mp4">Download the narrated walkthrough</a>.
</video>

In the 57-second film, watch the list narrow from two actions to one at **0:19**. At **0:33**, opening the call reveals the release meeting beside the planner. At **0:40**, moving it to **Someday** leaves the **Today** view empty. Switching the filter brings the call back.

## A plan you can change without editing the team’s issue

A task view can bring ordinary Markdown checkboxes together with linked issues from Gitea, GitHub and Linear. If two notes link to the same recognised issue, Desktop shows one result and keeps a link to each passage. The packaging task at **0:50** is one example. Its two links lead back to the meeting where the team agreed to do the work and the planning page where they picked it up again.

The shared Markdown page stores the filters. Desktop keeps your timing choices on this device, so moving the packaging task to **Someday** leaves the team’s issue status alone. You can build the planner from two small Markdown files. [Follow the planning guide](@/posts/plan-tasks-from-meeting-notes.md)

## Get Desktop 0.7.0

The Apple silicon macOS app and the x86-64 Omarchy package are available to Desktop members. Sign in to the release page for the packages and checksums. [Open the members’ release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.7.0)

The film was recorded in the native macOS editor. Vera’s synthetic narration uses Kyutai Pocket TTS and VCTK speaker p229, enhanced by ai-coustics. [Voice credits](https://huggingface.co/kyutai/tts-voices) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)
