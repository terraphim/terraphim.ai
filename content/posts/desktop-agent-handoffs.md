+++
title = "Hand off a task to Codex or Claude in Terraphim Desktop v0.13.0"
description = "Watch a Today task become a documentation draft, a Gitea issue become a pull request and a Linear ticket keep its link to GitHub on retry."
date = 2026-12-04
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "Markdown", "Gitea", "Linear"]
[extra]
social_image = "/demos/desktop-v0130/today-documentation.jpg"
+++

A Markdown checkbox is enough to start a documentation job in Terraphim Desktop v0.13.0. When the work already has a Gitea issue or a Linear ticket, you can start there instead and ask an agent to prepare a pull request. These three narrated demos show what comes back to Desktop and what happens when you run the task a second time.

## Hand off a task from Today

Write `- [ ] Generate documentation` in a Markdown note, choose **Today** in its planning menu, then select **Hand off to agent** on the task row. Choose the project files the agent may read and the runner you want to use. In the demo, Claude drafts a guide for the sample Beacon project. A retry with Codex stays on Gitea issue #45. Save the draft as a new note, then open it again from Inbox. The original note still contains your task.

You can reach the same setup from the command palette. Press **⌘K** on macOS or **Ctrl+K** on Omarchy, type **write docs** or **document this project**, and press Return. To use your own phrases, edit the Markdown aliases under **Task settings → Agent handoff commands…**.

<video width="1600" height="900" controls playsinline preload="metadata" aria-label="Hand off a Today task and reopen its documentation draft" poster="/demos/desktop-v0130/today-documentation.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v0130/today-documentation.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-v0130/today-documentation.vtt">
  <a href="/demos/desktop-v0130/today-documentation.mp4">Download the narrated demo</a>.
</video>

<details>
<summary>Read the transcript (50 seconds)</summary>
<p>Here’s a plain Markdown task: generate documentation. Open its planning menu, choose Today, and it appears in the Today view. Choose Hand off to agent. Select the source files and pick Claude or Codex. The first run links this task to an issue on the tracker.</p>
<p>There’s a keyboard shortcut to the same setup. Open the command palette, type “write docs”, and press Return. The aliases live in the Markdown definition. “Document this project” opens the same command. You can change those phrases in Settings.</p>
<p>Here’s the draft from our sample Beacon project. We started with Claude, then retried with Codex. Both attempts point to issue forty-five on the same tracker. Save the draft as a new note. Later, open the task from Inbox.</p>
<p>The saved result is linked to that same issue, and the source file is untouched.</p>
</details>

## Turn a Gitea issue into a pull request

The example issue asks for a function that adds only positive readings. Type **gitea to pr** in the palette, choose the local checkout, paste the issue URL and enter the base branch. **Show Markdown command** lets you read the instructions before you run them.

Codex claims issue #1, implements the function, runs three tests and opens PR #2. Run the same handoff again and Desktop reports the same PR and commit. To inspect a change independently, choose **structured PR review**, select the checkout and enter the PR URL. The report appears in Desktop.

<video width="1600" height="900" controls playsinline preload="metadata" aria-label="Deliver a Gitea issue and review its pull request" poster="/demos/desktop-v0130/gitea-to-pr.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v0130/gitea-to-pr.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-v0130/gitea-to-pr.vtt">
  <a href="/demos/desktop-v0130/gitea-to-pr.mp4">Download the narrated demo</a>.
</video>

<details>
<summary>Read the transcript (48 seconds)</summary>
<p>This sample issue asks for a function that adds only positive readings. In Desktop, open the command palette and type “Gitea to PR”. Choose the local checkout, paste the issue link, and enter the base branch. Here we’re using Codex. Run workflow starts the handoff.</p>
<p>The agent claimed the issue, added the function and tested it with mixed signs and non-positive values. All three tests passed. The run opened pull request two for issue one. The result appears in the panel where we started.</p>
<p>A second run reused pull request two. The head commit stayed the same, and the agent released its claim and reservation. To request another review, type “structured PR review”. Give it the local checkout and the pull request URL. The independent reviewer returns its findings in Desktop.</p>
</details>

## Deliver a Linear ticket to GitHub

Type **linear to pr**, select the local GitHub checkout, then enter the Linear issue key and base branch. In this demo the ticket asks for an exact heading, *Workshop handoff*. The agent changes the heading, tests the wording and opens GitHub PR #1. It records the PR link and commit on the Linear ticket. A second run from the same window finds that PR again, leaving one delivery comment on the ticket.

<video width="1600" height="900" controls playsinline preload="metadata" aria-label="Deliver a Linear ticket and reuse its GitHub pull request" poster="/demos/desktop-v0130/linear-to-pr.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v0130/linear-to-pr.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-v0130/linear-to-pr.vtt">
  <a href="/demos/desktop-v0130/linear-to-pr.mp4">Download the narrated demo</a>.
</video>

<details>
<summary>Read the transcript (42 seconds)</summary>
<p>Our sample Linear ticket asks for one change: rename a workshop heading. Open the Desktop command palette and type “Linear to PR”. Choose the local GitHub checkout, enter the Linear issue key, and set the base branch to main. Select the agent and run the workflow. The agent changed the heading to “Workshop handoff”.</p>
<p>A regression test checks the exact wording. It passed on the commit pushed to GitHub. Desktop reported pull request one. The agent added the link and the full commit identifier to the original Linear ticket. We ran it again from the same window.</p>
<p>The retry found the open pull request and reused it. One pull request, one commit, and one delivery comment on the ticket.</p>
</details>

## Get Desktop v0.13.0

The Apple silicon macOS app, x86-64 Omarchy package and checksums are available to Desktop members. Sign in to download the build for your machine. [Open the members’ v0.13.0 release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.13.0) · [Get Terraphim Desktop](https://terraphim-skills.md/software/terraphim-desktop/)
