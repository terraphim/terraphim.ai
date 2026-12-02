+++
title = "One cancelled file chooser, three Terraphim roles"
description = "Watch the Engineer, Architect and Operator investigate the same Markdown incident. Download the three role graphs, worksheets and films to run the workshops yourself."
date = 2026-12-02
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "knowledge graphs", "Markdown"]
[extra]
toc = true
social_image = "/demos/role-workshops/engineer.jpg"
+++

A member edits a Markdown note, opens the file chooser, then presses Escape. The file is still on disk, but the note has disappeared from the editor. What would it take to say the problem is fixed?

In these three workshops, select **check the release** in the same document and switch roles. Each role’s knowledge graph gives the phrase a different meaning. The chooser incident is fictional. The films show the actual command palette, definitions and alternatives in Terraphim Desktop v0.9.1.

[Download all three workshops and films (ZIP, 4.8 MiB)](/demos/role-workshops/terraphim-role-workshops.zip) · [Read the film transcripts](/demos/role-workshops/transcripts.md)

## Engineer · Verify the behaviour

Compare two candidate revisions. In the first trace, cancelling clears the active path, selection and unsaved text even though the saved file survives. In the second, all five document fields survive. The Engineer’s **Verify a behaviour change** action produces a report that the next person can trace to the candidate.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Engineer role workshop" poster="/demos/role-workshops/engineer.jpg" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/engineer.mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/engineer.vtt">
  <a href="/demos/role-workshops/engineer.mp4">Download the Engineer film</a>.
</video>

**Try it.** Open the sample note, cancel a second open and compare the visible text with the saved file. Record which revision you checked and what you observed.

## Architect · Decide who owns the document

The chooser reports a path, a cancellation or an error. The editor owns the open document. The Architect’s **Assess change compatibility** action asks whether a proposed fix preserves that agreement for existing callers, including someone who opens a note by pasting its path.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Architect role workshop" poster="/demos/role-workshops/architect.jpg" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/architect.mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/architect.vtt">
  <a href="/demos/role-workshops/architect.mp4">Download the Architect film</a>.
</video>

**Try it.** Fill in the contract for four events covering cancellation, a failed load, a successful load and an attempt to save a stale revision. Test the completed contract against the case brief.

## Operator · Decide who may receive the candidate

A passing test answers one readiness question. The Operator also needs the intended audience, the exact candidate digest and authority to publish. **Assess release readiness** can finish with a hold. After an authorised publication, **Verify member delivery** asks what the member and anonymous reader actually received.

<video controls playsinline preload="metadata" width="1600" height="900" aria-label="Terraphim Operator role workshop" poster="/demos/role-workshops/operator.jpg" style="display:block;width:100%;height:auto">
  <source type="video/mp4" src="/demos/role-workshops/operator.mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/role-workshops/operator.vtt">
  <a href="/demos/role-workshops/operator.mp4">Download the Operator film</a>.
</video>

**Try it.** Assess candidate B before and after the mandate arrives. Compare the members and public destinations, then check an intact payload against a deliberately damaged copy. The workshop uses local files and labelled access observations.

## Run the workshops

Extract the ZIP under your home directory. Open `index.html` to watch offline. For the hands-on exercises, open `project/README.md`. Each role has a worksheet under `project/exercises/` and takes about eight minutes. The facilitator guide includes expected results.

For the graph and search checks, you’ll need Git, Python 3.9 or later, the Terraphim agent CLI, `terraphim-grep` and the Desktop knowledge-graph helper (`terraphim-gpui-editor`) on your path. From the extracted `project` directory, initialise the Git root so Desktop can discover the three roles, then check the graph definitions.

```sh
git init -q
python3 .terraphim/scripts/bootstrap.py
python3 scripts/test-action-ontology.py
```

The check covers 19 actions and 13 handoffs. To try the phrase from the films, open `docs/action-ontology/try-the-roles.md` in Desktop, select **check the release**, choose **Switch role** in the command palette and open **Edit Alternatives**.

The workshop materials are public. Desktop members can sign in for the macOS and Omarchy packages. [Desktop v0.9.1 member downloads](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/releases/tag/v0.9.1)

Vera’s synthetic narration uses Kyutai Pocket TTS, KevinAHM’s ONNX export and VCTK speaker p229, enhanced by ai-coustics. [Pocket TTS](https://huggingface.co/kyutai/pocket-tts) · [ONNX export](https://huggingface.co/KevinAHM/pocket-tts-onnx) · [Voice reference](https://huggingface.co/kyutai/tts-voices) · [CC BY 4.0 licence](https://creativecommons.org/licenses/by/4.0/)
