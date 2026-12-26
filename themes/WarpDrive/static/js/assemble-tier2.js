// Tier 2: optional narrow generative slot via Chrome's built-in Prompt API.
// Loaded only when the flag (?tier2=1 or localStorage terraphim.tier2=1)
// is set. Hard rules from the spec:
//  - proceed only when LanguageModel.availability() === 'available'
//    (never trigger a model download);
//  - on-device only; <=60 token output; hard timeout; grounding check;
//  - any failure keeps the authored line.
export async function run(stage, asm) {
  const lead = stage && stage.querySelector('.assemble-lead');
  const report = (s) => {
    if (window.__terraphimAssemble) window.__terraphimAssemble.tier2 = s;
    console.info('[terraphim assemble] tier2:', s);
  };
  try {
    if (!lead || typeof LanguageModel === 'undefined' || !LanguageModel.availability) {
      report('unavailable'); return;
    }
    if (await LanguageModel.availability() !== 'available') {
      report('unavailable'); return;
    }
    const source = [...stage.querySelectorAll('.assemble-lead, .assemble-card')]
      .map((el) => el.textContent.trim()).join('\n');
    const session = await LanguageModel.create({
      initialPrompts: [{ role: 'system',
        content: 'You rephrase one marketing line. Output a single line of at most 30 words. No numbers, no URLs, no commands, no claims beyond the source text.' }],
      expectedOutputs: [{ type: 'text', languages: ['en'] }],
    });
    const text = source.split('\n')[0];
    const out = await Promise.race([
      session.prompt('Rephrase for this audience, keeping meaning identical: ' + text),
      new Promise((_, rej) => setTimeout(() => rej(new Error('tier2 timeout')), 5000)),
    ]);
    if (session.destroy) session.destroy();
    const line = String(out).trim().replace(/\s+/g, ' ');
    if (!line || line.split(' ').length > 60) { report('rejected:length'); return; }
    // Grounding: no digits or URLs that are not in the supplied blocks.
    const borrowed = (line.match(/https?:\/\/\S+|\d[\d.,%]*/g) || [])
      .filter((tok) => !source.includes(tok));
    if (borrowed.length) { report('rejected:ungrounded-token'); return; }
    // Grounding: every thesaurus concept used must appear in the source.
    const ids = (t) => new Set(JSON.parse(asm.find_matches(t)).map((m) => m.id));
    const src = ids(source), gen = ids(line);
    if ([...gen].some((id) => !src.has(id))) { report('rejected:ungrounded-concept'); return; }
    lead.textContent = line;
    report('applied');
  } catch (e) {
    report('error');
  }
}
