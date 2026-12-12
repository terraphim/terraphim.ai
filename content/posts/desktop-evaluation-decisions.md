+++
title = "Review an agent’s evidence in Terraphim Desktop v0.14.0"
description = "Run a nine-check evaluation, accept a scoped validation and see how a Gitea reviewer authorises one action or requests fresh evidence."
date = 2026-12-04
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "Gitea", "evaluations"]
[extra]
social_image = "/demos/desktop-v0140/approval-workshop.jpg"
+++

Codex drafted the documentation. Claude retried it. Did the person opening Inbox and the document task list still see the same issue? In **Assistant → Decisions**, the reviewer can inspect the observations, see which build they cover and accept the claim. Permission to write the result back to the issue takes a separate decision.

<video width="1600" height="900" controls playsinline preload="metadata" aria-label="Review a validation, approve one Gitea action and request fresh evidence in Terraphim Desktop" poster="/demos/desktop-v0140/approval-workshop.jpg" style="display:block;width:100%;height:auto">
  <source src="/demos/desktop-v0140/approval-workshop.mp4" type="video/mp4">
  <track kind="captions" srclang="en" label="English" src="/demos/desktop-v0140/approval-workshop.vtt">
  <a href="/demos/desktop-v0140/approval-workshop.mp4">Download the narrated walkthrough</a>.
</video>

The 1 minute 52 second recording uses the native macOS development build of Decisions and a disposable Gitea project. The documentation retry evidence comes from the downloaded Apple silicon v0.13.0 package.

<details>
<summary>Read the transcript</summary>
<p>Start with Desktop issue one forty-two. A documentation task goes to Codex, then to Claude for a retry. When the reviewer opens the task again, which issue and which draft do they see? In Vercel’s greeting example, the prompt asks for a greeting below a heading. The grader looks for the words in the source and runs the build. For Desktop, we need to know what Inbox actually opened. Four openings must point to one issue, and both attempts must produce just one saved draft. Nine checks pass. Remove one Inbox capture, or change one saved byte, and the corresponding check fails. In the Desktop assistant, open Decisions. The queue groups the requests by the agent who raised them. Open the validation for the documentation retry. The claim is limited to the packaged Mac build. Expand the evidence. Inbox and the document task list each reopened issue one after both attempts. The timeline shows Codex first, then Claude. One saved draft matched the reviewed bytes. An Omarchy result would need its own evidence. Choose Accept validation in Gitea. Desktop copies a command tied to this proposal and opens its source conversation. The named reviewer pastes it and submits it. Gitea records the decision, and the open card picks up the result. A separate request asks permission to record the reviewed result on the disposable issue. Read the destination and the consequence. Choose Approve once. In Gitea, the named reviewer submits the command for that proposal. The agent uses the grant and posts the result once. You can see the reviewer’s approval and the agent’s comment on the same issue. Here the evaluation covers an older revision. Desktop withholds approval. Choose Request fresh review and submit the comment. Gitea keeps the decision pending while the agent gathers evidence for the new revision.</p>
</details>

## Replay the evaluation

The workshop adapts Vercel’s greeting example. It puts the task in `PROMPT.md` and the assertions in `EVAL.ts`. For the Desktop retry, the grader reads the native panel captures and Gitea timeline, counts two attempts, and compares the saved draft with the reviewed bytes. [Vercel’s example](https://github.com/vercel-labs/agent-eval/blob/d901a988b2da633d063203b688956083c4d84159/packages/agent-eval/src/lib/init.ts#L191-L219)

Download and extract the workshop, open `flow.md`, then run the following from the extracted directory with Node.js 20 or later. The replay works offline. [Download the runnable workshop](/demos/desktop-v0140/desktop-eval-workshop.zip)

```sh
cd eval
node replay.mjs
```

Nine checks passed on the original receipts. Two negative controls show what the grader catches. Changing one saved byte fails the draft check. Removing the Claude Inbox capture fails the check for that reopening.

## Review the three requests

| In the recording | What the reviewer does | What Gitea records |
| --- | --- | --- |
| 0:48 · Validation | Compare the four task openings and the saved draft, then accept the macOS claim. | The named reviewer’s decision against the exact proposal. |
| 1:18 · One-time approval | Inspect the destination, choose **Approve once in Gitea** and submit the prepared command in the source conversation. | One approval. The agent posts one result on the disposable issue. |
| 1:39 · Stale revision | Compare the two revisions and choose **Request fresh review**. | A follow-up comment. The request stays pending. |

The current Desktop release, with the Apple silicon macOS ZIP, x86-64 Omarchy package and SHA-256 checksums, is available from the download page. [Get Terraphim Desktop](https://terraphim-skills.md/software/terraphim-desktop/)
