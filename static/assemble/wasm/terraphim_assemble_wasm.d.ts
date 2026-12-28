/* tslint:disable */
/* eslint-disable */

/**
 * A live `terraphim_rolegraph::RoleGraph` + loaded policy. Construct
 * once; `assemble` and `suggest` query the real graph per call.
 */
export class AssembleWasm {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Decide the variant for a signals JSON object:
     * `{chooser, for_param, utm_content, referrer_host, text}` ->
     * `{role, score, blocks[], block_ranks{}, matched_concepts[],
     *  query, engine, graph_nodes, graph_edges, graph_docs, trace[]}`.
     *
     * Deterministic: same inputs, same output, including the trace.
     * The role comes from the rule table; the block order comes from a
     * real `RoleGraph::query_graph` call over the indexed corpus.
     */
    assemble(signals_json: string): string;
    /**
     * Concept matches in free text: `[{id, nterm}]`. Used by the Tier-2
     * grounding check, which must show that every concept in generated
     * text already appears in the supplied authored blocks.
     */
    find_matches(text: string): string;
    /**
     * Build the graph from the visitor-roles thesaurus JSON and the
     * policy JSON, then index every block and role document.
     */
    constructor(thesaurus_json: string, policy_json: string);
    /**
     * `{nodes, edges, documents}` — live graph stats for the
     * "Powered by Terraphim RoleGraph" indicator.
     */
    stats(): string;
    /**
     * RoleGraph-ranked block suggestions for the site search popup:
     * `suggest(text, role_or_null, limit)` -> `[{block, title, href,
     * graph_rank, roles}]` ordered by the graph query on `text`.
     */
    suggest(query: string, role: any, limit: number): string;
}

export function init(): void;

export function version(): string;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly __wbg_assemblewasm_free: (a: number, b: number) => void;
    readonly assemblewasm_assemble: (a: number, b: number, c: number) => [number, number, number, number];
    readonly assemblewasm_find_matches: (a: number, b: number, c: number) => [number, number, number, number];
    readonly assemblewasm_new: (a: number, b: number, c: number, d: number) => [number, number, number];
    readonly assemblewasm_stats: (a: number) => [number, number, number, number];
    readonly assemblewasm_suggest: (a: number, b: number, c: number, d: any, e: number) => [number, number, number, number];
    readonly init: () => void;
    readonly version: () => [number, number];
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_exn_store: (a: number) => void;
    readonly __externref_table_alloc: () => number;
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
