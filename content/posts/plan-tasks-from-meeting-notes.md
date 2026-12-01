+++
title = "Build a daily planner from Markdown meeting notes"
description = "Make a live task view, filter a meeting checklist by context, and move a call between Today and Someday. Follow either task back to its source."
date = 2026-12-01
[taxonomies]
categories = ["Technical"]
tags = ["Terraphim", "desktop", "Markdown", "checklists"]
[extra]
toc = true
+++

Suppose you have ten minutes between meetings and a short list of calls to make. You can ask Terraphim Desktop 0.7.0 to show open calls across a folder of notes. Each result remembers the passage it came from.

## Start with two Markdown files

For this walkthrough, install Desktop and its separate `terraphim-gpui-editor` helper. Put the helper on the desktop session’s `PATH` so the app can open and save Markdown. On macOS, the release README includes the setup for launching from Finder. [Desktop 0.7.0 helper setup for members](https://git.terraphim.cloud/terraphim/terraphim-ai-desktop-nsh/src/tag/v0.7.0/README.md)

Create a folder called `Release notes` inside your home directory. Save this as `Meeting.md` in that folder.

```markdown
# Release meeting

Decisions from the release review.

- [ ] Call the release team #calls
- [ ] Review the deployment notes #release
```

In the same folder, create `Planner.md` with a heading and a paragraph.

```markdown
# Release planner

Follow up on the release meeting.
```

1. Open `Planner.md` in Desktop. Open the command palette with **⌘K** on macOS or **Ctrl+K** on Omarchy. Choose **Insert task view**. It starts with open tasks on this page, so the new planner is empty.
2. In the view, select **Choose folder**, enter the full path to your `Release notes` folder and choose **Use folder**. Both checkboxes from the meeting now appear in the planner.
3. Select **Context**, enter `#calls` and press **Enter**. Only *Call the release team* remains. Its source reads **Meeting.md › Release meeting**.

A page reference such as `[[Desktop]]` can also supply a context. If you select a suggestion from your active knowledge role, the view saves that concept’s current names and synonyms with its filters.

## Set aside a call for today

Use the calendar **beside the call** and choose **Today** to plan the task. Then select **Any time** at the top of the view and choose **Today**. The first control changes the task’s plan. The second chooses which tasks you see.

Select the task title to read the original meeting passage in the knowledge trail. Return to the planner, use the row’s calendar to choose **Someday**, and watch the call disappear from Today. Change the top filter to **Someday** to see it again.

You can also choose **This week** for work you have yet to assign to a particular day. The week starts on Monday. Unfinished commitments from earlier days appear under **Carried forward** in Today. **Clear plan** removes the timing choice and makes the task available under **Unplanned**.

Save the planner. In **Source**, its `terraphim-task-view` block holds the filters. Planning a local checkbox gives it a stable identifier in the original Markdown, so save that note if you planned a task on the page you are editing. The personal plan stays on this device.

## Bring a linked issue into the same view

Configure the relevant connection in **Task settings** and sign in through its CLI or MCP connection so Desktop can read the issue’s current state. In a meeting checkbox, link the issue URL from Gitea, GitHub or Linear and add the context you want to search for. A second checkbox in another note can link the same issue.

Set the planner to **Any time**, keep **All sources** selected and use **Refresh task view** after editing another file. A recognised issue has one result, with a source link for each mention. Choose **Gitea**, **GitHub**, **Linear** or **Markdown** under **All sources** to narrow the list. Refresh the view again after someone closes the issue in its tracker.

The release film shows a Gitea issue with both source links visible. [Watch the Desktop 0.7.0 walkthrough](@/posts/desktop-070-live-task-views.md)
