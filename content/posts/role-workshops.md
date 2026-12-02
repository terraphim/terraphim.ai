+++
title = "Three bundled roles in Terraphim Desktop v0.10.0"
description = "See how Engineer, Architect and Operator interpret “check the release” on first launch. Watch the three films and download the worksheets to try the same case."
date = 2026-12-02
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge graphs", "Markdown"]
[extra]
toc = true
social_image = "/demos/role-workshops/engineer.jpg"
+++

A member edits a Markdown note, opens the file chooser, then presses Escape. The file is still on disk, but the note has disappeared from the editor. What would it take to say the problem is fixed?

Each film starts from the notarised macOS build of Desktop v0.10.0 and a fresh profile. Open an ordinary Markdown note, choose **Switch role** from the command palette and the Engineer, Architect and Operator are already there. All three read the same words, **check the release**. Their knowledge graphs send you to three different actions. The chooser incident in the worksheets is fictional.

[Download the films and workshops (ZIP)](/demos/role-workshops/terraphim-role-workshops.zip?v=0.10.0) · [Read the transcripts](/demos/role-workshops/transcripts.md?v=0.10.0) · [Desktop v0.10.0 member release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.10.0)

Running the workshops in Desktop v0.10.0 requires the separate `terraphim-gpui-editor` document helper on the app’s launch PATH. The task-helper download does not include it. [Get Desktop for Apple silicon macOS or Omarchy x86-64](https://terraphim-skills.md/software/terraphim-desktop/) · [Member setup instructions for v0.10.0](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/src/tag/v0.10.0/README.md)

## Engineer · Verify the behaviour

Compare two candidate revisions. In the first trace, cancelling clears the active path, selection and unsaved text even though the saved file survives. In the second, all five document fields survive. The Engineer’s **Verify a behaviour change** action produces a report that the next person can trace to the candidate.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Engineer role workshop" poster="/demos/role-workshops/engineer.jpg?v=0.10.0" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/engineer.mp4?v=0.10.0">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/engineer.vtt?v=0.10.0">
  <a href="/demos/role-workshops/engineer.mp4?v=0.10.0">Download the Engineer film</a>.
</video>

**Try it.** Open the sample note, cancel a second open and compare the visible text with the saved file. Record which revision you checked and what you observed.

## Architect · Decide who owns the document

The chooser reports a path, a cancellation or an error. The editor owns the open document. The Architect’s **Assess change compatibility** action asks whether a proposed fix preserves that agreement for existing callers, including someone who opens a note by pasting its path.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Architect role workshop" poster="/demos/role-workshops/architect.jpg?v=0.10.0" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/architect.mp4?v=0.10.0">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/architect.vtt?v=0.10.0">
  <a href="/demos/role-workshops/architect.mp4?v=0.10.0">Download the Architect film</a>.
</video>

**Try it.** Fill in the contract for four events covering cancellation, a failed load, a successful load and an attempt to save a stale revision. Test the completed contract against the case brief.

## Operator · Decide who may receive the candidate

A passing test answers one readiness question. The Operator also needs the intended audience, the exact candidate digest and authority to publish. **Assess release readiness** can finish with a hold. After an authorised publication, **Verify member delivery** asks what the member and anonymous reader actually received.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Operator role workshop" poster="/demos/role-workshops/operator.jpg?v=0.10.0" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/operator.mp4?v=0.10.0">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/operator.vtt?v=0.10.0">
  <a href="/demos/role-workshops/operator.mp4?v=0.10.0">Download the Operator film</a>.
</video>

**Try it.** Assess candidate B before and after the mandate arrives. Compare the members and public destinations, then check an intact payload against a deliberately damaged copy. The workshop uses local files and labelled access observations.

## Run the workshops

**Try the bundled roles first.** Sign in to the [Desktop v0.10.0 member release](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.10.0) for the Apple silicon macOS app or the x86-64 Omarchy package. Keep the Markdown helper (`terraphim-gpui-editor`) on Desktop’s launch PATH. Save the [sample note](/demos/role-workshops/fresh-install.md?v=0.10.0) in an ordinary folder outside a Git checkout, or write **check the release** in a Markdown file of your own.

1. Open the file with **⌘O** on macOS or **Ctrl+O** on Omarchy.
2. Press **⌘K** or **Ctrl+K**, choose **Switch role**, then select **Terraphim Engineer**.
3. Select the phrase **check the release** and open **Edit Alternatives**. Close the panel and repeat with **Terraphim Architect** and **Terraphim Operator**. The definition changes while the note stays open.

**Run the hands-on case.** Extract the public workshop ZIP and open `index.html` to watch offline. The three exercises under `project/exercises/` take about eight minutes each. They use project-local copies of the role graphs so you can edit examples and compare results. The worksheets and facilitator guide are included.

For the command-line exercises, follow `project/README.md` to initialise the training project and check its 19 actions and 13 handoffs. The three packaged Desktop roles are available before you set up this lab.

Vera’s synthetic narration uses Kyutai Pocket TTS, KevinAHM’s ONNX export and VCTK speaker p229, enhanced by ai-coustics. [Pocket TTS](https://huggingface.co/kyutai/pocket-tts) · [ONNX export](https://huggingface.co/KevinAHM/pocket-tts-onnx) · [Voice reference](https://huggingface.co/kyutai/tts-voices) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)
