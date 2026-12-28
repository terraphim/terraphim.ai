# Terraphim Desktop v0.10.0 workshop transcripts

## Terraphim Engineer

**0:00 · The case**

A member cancels the Markdown chooser. Their open note disappears. As the engineer, what would convince you the fix works?

**0:08 · Use the bundled roles on first launch**

On first launch, open an ordinary Markdown note. All three roles are built in. You can skip the repository, the configuration file, and the workshop import. Open the command palette and switch to Terraphim Engineer. Select the phrase “check the release”. Edit Alternatives opens “Verify a behaviour change”. “Run the regression” is another way to find that action.

**0:34 · Follow the knowledge graph**

Read the knowledge graph from verification to candidate preparation. Preparing a release candidate depends on verifying the behaviour change. It needs the change set and a verification report.

**0:47 · Replay the workshop**

In the workshop, open the sample note. Open the chooser again, then cancel. Check the text and the saved file. Record the revision and both observations.

**0:59 · Hand over the evidence**

Hand the operator a candidate manifest linked to that report. Someone else can identify exactly what you tested.

## Terraphim Architect

**0:00 · The case**

A cancelled file chooser leaves the editor empty. As the architect, decide which part of the system owns the open document.

**0:09 · Use the bundled roles on first launch**

On first launch, open an ordinary Markdown note. All three roles are built in. You can skip the repository, the configuration file, and the workshop import. Switch to Terraphim Architect and select “check the release”. Edit Alternatives now opens “Assess change compatibility”. One alternative is “review contract compatibility”.

**0:35 · Follow the knowledge graph**

In this graph, defining an integration contract depends on assigning a source of truth. The editor owns the open document. The chooser reports a path, a cancellation, or an error.

**0:49 · Replay the workshop**

Write down two acceptance cases. Choosing a new file opens it. If you cancel, the previous document and its contents stay intact. Check that opening by path still works.

**1:02 · Hand over the evidence**

Give the engineer the acceptance contract. It describes an observable result that another client can test.

## Terraphim Operator

**0:00 · The case**

The engineer offers a release candidate for members only. As the operator, can you authorise delivery from a passing test alone?

**0:08 · Use the bundled roles on first launch**

On first launch, open an ordinary Markdown note. All three roles are built in. You can skip the repository, the configuration file, and the workshop import. Switch to Terraphim Operator and select “check the release”. Edit Alternatives opens “Assess release readiness”. Here the phrase means a go or no-go check.

**0:34 · Follow the knowledge graph**

Follow the graph. Publication depends on readiness. Checking member delivery depends on publication. Each step has its own record.

**0:45 · Replay the workshop**

In the exercise, the candidate has evidence, but the operating mandate is missing. Record “hold” against the candidate. Once authority arrives, check its scope and verify the exact digest before a go decision.

**1:00 · Hand over the evidence**

After authorised publication, test access as a member and as an anonymous reader. A delivery receipt records what each audience actually received.
