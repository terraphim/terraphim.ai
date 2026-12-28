# Can we release the new search?

A hands-on workbook for Terraphim AI Desktop 0.16.1 · macOS and Omarchy

**Watch alongside the exercise.** Open Onboarding.mp4 in the kit or [watch the guided exercise online](https://terraphim.ai/posts/desktop-onboarding/). The film follows the checklist, the evidence search and the final decision. Use the video chapters to pause and try each step. The transcript includes chapter times.

You own Friday’s release. A colleague says Search is ready. Your job is to check the evidence, decide whether to ship and leave the next person a useful note. The people and results in this exercise are fictional.

**Start here.** Desktop v0.16.1 includes the editor. If you use v0.16.0, install terraphim-gpui-editor separately before you start. Put a copy of this file in a writable folder. Open it with **⌘O** on macOS or **Ctrl+O** on Omarchy. In the instructions below, **Mod** means ⌘ or Ctrl respectively. **Mod+K** opens the command palette. **Esc** dismisses it. You can also use **More tools**.

For a five-minute first run, do **First edit**, **Find the evidence** and **Your handover**. The other sections are practice routes you can return to later. Each tells you when you need a helper, an account or a server. Keep the original file so you can repeat an exercise.

## First edit

- [ ] Check the release with Sam. #release
- [ ] Identify the rollback owner. #release
- [ ] Generate documentation. #writing
- [ ] Compare keyboard navigation on a narrow screen. #research

Replace Sam with your name in the first row. Tick it and press **Mod+S**. Switch to **Source** to see the Markdown checkbox, **Preview** to read it and **Document** to keep editing. Reopen the file and check that your name and tick survived.

On a blank line type a slash and choose a heading, list or quote. Undo the change. Choose **Copy clean Markdown** to take a copy without editor metadata. To keep a supporting observation underneath a larger topic, choose **Open Nested Notes**, add a root note called Release, then a child called Evidence. Edit the child, move it and select it in the outline to return to the text.

**Try a reversible edit.** In Source, select a few words of ordinary prose and open the palette. Choose **Ghost selection**, inspect Preview, then **Revive ghost text** on the affected range. Try **Stash selection to overflow** followed by **Pull from overflow**. On a document alternative, cycle through the next and previous options. Undo the practice edits before continuing. Leave block identifiers and note comments in place.

## Find the evidence

From the document press **Mod+Shift+F**. In **Page**, search for the code made by joining **LIME** and **42** with a hyphen. There are two sample records. Use the arrow keys and **Enter** to open each passage. Choose **Return to page** after each result. Click in the document before typing again. Which result changes your decision?

**LIME-42 · Mac report.** Alex opened Search, selected a result and returned to the same paragraph. The keyboard check passed.

**LIME-42 · Omarchy report.** Jo could open the result. In a narrow tile, returning to the paragraph lost keyboard focus. Jo will repeat the check after a fix. Priya is the rollback owner.

**Try a different scope.** Press **Tab** or **Shift+Tab** in Search. Active role searches concepts. Folder uses the terraphim-grep helper. In Folder press **Mod+L**, enter an absolute path to your practice folder and press **Enter**. Use **Escape** to leave Search. Start from the document toolbar in this release.

## Follow a knowledge trail

Place the caret in **Identify the rollback owner** and choose **Explore this line**. Open a definition if your role has one, or search the page for “rollback owner”. Open the Omarchy passage. Keep the source, then draft a prompt asking who must repeat the check. Use **Return to page** to get back to the original row.

Scroll over the breadcrumb strip to travel between sheets. Scroll inside a sheet to read it. To practise the treemap, put a second Markdown note containing “rollback owner” in the practice folder. Run a Folder search from the trail, then choose **Map**. Larger tiles represent more matches. Use arrows or **H J K L** to move, **Enter** to open and **U** to go up. On a passage press **X** to keep it and **C** to inspect kept evidence. Choose **List** for reading order.

## Change the question by changing the role

With the editor helper available, choose **Switch role** from the palette. Select the phrase **check the release** in this sentence and choose **Edit Alternatives**. Repeat with each bundled role. Compare the proposed action before changing any text.

- **Terraphim Engineer** — Verify a behaviour change. Which keyboard action failed?
- **Terraphim Architect** — Assess change compatibility. Which window sizes and platforms must agree?
- **Terraphim Operator** — Assess release readiness. Who can roll back, and what evidence is still missing?

Choose **Set theme for current role…**, pick Nord and switch away and back. Try **Follow system** to track the Omarchy palette or the Mac’s appearance. Restore the original choice afterwards.

**Make the vocabulary yours.** Choose **Create new role** and call it Release practice. Use **Copy role folder** to locate its empty Markdown graph. Create a file named rollback-owner.md there with the following content, then choose **Reload knowledge graph**.

```markdown
# Rollback owner
synonyms:: rollback lead

The person authorised to restore the previous release.
```

Open that concept, edit its synonyms and add **recovery captain** on a new line. Save synonyms. Type “recov” on a fresh line, accept the completion and search for the new phrase in **Active role**. Check that the same concept appears in alternatives, search and completion. Choose **Next alternative** and **Previous alternative**, then **Show alternatives graph**. On a concept with declared relationships, inspect the outline and map. Compare declared links with terms that merely appear together. Switch back to your original role. [Three role workshops](https://terraphim.ai/posts/role-workshops/)

## Plan the follow-up

Use **Insert task view** from the palette on a blank line below. Choose open tasks on this page, filter by **#release** and compare the result with the checklist. Clear the tag filter to see the writing and research tasks. Try a folder view after adding another Markdown note. Open a result to return to its source.

- [ ] Repeat the narrow-window check with Jo. #release
- [ ] Record the result for Priya. #release

Choose **Plan → Today** for Jo’s check, **This week** for the handover and **Someday** for the research task. Filter by each plan. Save the document to keep its task identifiers. Plans live on this device. Unfinished earlier commitments appear under **Carried forward** in Today.

**Tomorrow needs a time.** With the agenda-enabled terraphim-agent helper, choose **Reserve or edit task time**, select Jo’s task and choose **New reservation**. Enter a time tomorrow, 20 minutes and your time zone. Save with Enter. In **Calendar**, try **today**, **tomorrow**, **thisweek** and **fortnight**. The fortnight view starts today. Move the reservation, verify the new start, then cancel it with **Mod+Shift+Backspace** in the edit form. Check that the underlying task is still there.

## Connect an Inbox

Use a disposable project for practice. In **Task settings**, choose one provider. Complete sign-in outside Desktop and make sure the helper is available when the app starts from Finder or the Linux launcher.

- **Gitea** — Configure `GITEA_URL` and the signed-in gitea-robot or gtr CLI. Enter owner/repository.
- **GitHub** — Use an authenticated gh CLI or the official GitHub MCP server. Enter owner/repository.
- **Linear** — Use lc from linearctl or the official Linear MCP server. Enter the workspace slug, team key and optionally the project UUID for new issues.

For MCP, authenticate in MCPorter and supply the configured server name or HTTPS endpoint. Choose **Test connection**, then **Save connection**. Confirm the intended destination by opening a real issue. The last profile saved becomes the default for Inbox and new issues. Other saved profiles still resolve their links.

Choose **Open Inbox**. Inspect a card, its checklist, linked tasks and dependencies. In a practice conversation choose **Create linked task**, check the quotation and original link, choose this copy of the workbook and plan the task for Today. Open the source from the receipt. Choose **Create issue** only if you intend to create a remote issue.

To compare providers, put one real checklist link from each saved source in this file. Use the pattern below with your actual URLs, outside the code block. Refresh the task view and check each status against its source. In Gitea you can also use the slash menu to insert an existing issue, create one from the current block or inspect its **Task tree**.

```markdown
- [ ] [Repeat the keyboard check](PASTE_THE_REAL_ISSUE_URL_HERE)
```

**Check who owns the work.** On a Gitea card compare the prerequisites and subtasks in the outline and Map. With an agent identity configured, **Claim task** shows who holds the lease. On a disposable handoff try **Respond to handoff**. **Acknowledge** records that you handled an Inbox item. An approval is a separate decision.

**Capture from the browser.** In Terraphim AI Context, copy the ID under **Connect to Desktop**. In Task settings, choose Chrome or Chromium, enter the ID and choose **Pair extension**. Select a passage in the browser and choose **Capture as linked task**. Check the quotation and source before saving it.

## Hand one task to an agent

With a disposable Gitea project, a configured command helper and an authorised Codex or Claude CLI, plan **Generate documentation** for Today. On that row choose **Hand off to agent**. Review the source files, runner and command before starting. Open **Project documentation** and inspect the draft. Retry with the other runner if available. Match the issue number in Inbox and the document task list. Two attempts should lead back to one issue.

Try the aliases **write docs** and **document this project** in the palette. Both open the documentation handoff. Use **Task settings → Agent handoff commands…** to inspect the Markdown definitions. In a trusted project, choose **Project commands**, locate the folder containing .terraphim/commands, choose **Find commands** and inspect a definition. Run a read-only command and use **Copy output**. A verified calendar answer can offer **Open in Task Calendar**.

Inspect **Structural PR review**, **Gitea issue to PR** and **Linear issue to PR** in the palette. Review the target and checkout. The delivery workflows can publish branches and PRs. Close the panel after inspection unless you have a disposable target and permission to publish.

## Ask, stop and decide

With a connected Terraphim Server, open **Assistant → Chat**. Start a new chat under the role you want. Type a known concept and a space to pin it. Press Escape immediately to undo a pin. Paste both sample reports, then ask “What evidence would you need before releasing?” Expand the search trace if present and follow its source.

With a usage-reporting provider and server 1.24.0 or later, compare the completed reply’s token counts before and after reopening. Ask for a longer plan, press **Stop** while it streams and reopen the chat. Look for partial text with no final total. The stopped marker is local to this device.

With a Proxy role configured for **auto**, ask it to “think through the failed check”, then “implement a checklist for the retest”, then “continue”. Compare the chosen models in the proxy log. Routing depends on your configured keywords. For this exercise, the server role needs the Terraphim Proxy provider and the model set to **auto**. Ask your server operator which models handle planning and execution.

With the terraphim-agent decisions helper and a practice request from a configured Gitea agent, choose **Needs your decision**. Compare the revision, proposed action, checks and gaps. Validation records whether the evidence supports the claim. A one-time approval permits the named action once. If the revision changed, request fresh review. If the narrow-window check is missing, request evidence. Use the exercise below to write your answer before acting.

## Trace a change back to its author

Use **Open local session record** with a recorded JSONL file, or **Open Gitea session** with an accessible repository and session ID. In **Open Gitea file provenance**, choose a committed path and revision. Select a marked gutter group and open its read-only session. Compare the cited commit with the reviewed revision. A moved branch with an outdated expected commit should require a fresh lookup.

## Your handover

Complete these lines in your own words. Save and reopen the workbook. Ask a colleague to use your citation to recover the same evidence.

- **Decision** — Ship or hold, and why?
- **Evidence** — Which report changes the decision?
- **Next action** — Name the person, the check and the time.
- **Rollback** — Who can restore the previous release?

**Self-check.** The Omarchy report still has a focus failure. Hold the release until Jo repeats the narrow-window check successfully. Priya owns rollback. A passing result on the Mac covers only one platform.

To return later, use **Show editor** in the menu bar or tray. **Command palette…** and **Project commands…** are also available there. Choose **Quit Terraphim AI Desktop** when finished.

## Practise another workflow

Reuse the same checklist and handover format for any of these nine exercises. Choose one group and keep a source passage for each decision.

- **Research and decisions** — Reading to experiment, benchmark adoption, parallel research.
- **Review and communication** — Requirement to review, mirror reconciliation, release to audience drafts.
- **Evidence and handover** — Evidenced total, role vocabulary, first-day handover.
