# Second annotator (DECISIONS.md, 28 Nov 2026)

| File | Annotator | Date | Prompt |
|---|---|---|---|
| `data/judge_validation_llm.csv` | Claude (`claude-opus-5-5`, Anthropic), in the Claude Code session that built the pipeline | 28 Nov 2026 | `docs/judge_validation_llm_prompt.md` |
| `data/faithfulness_llm.csv` | same | 28 Nov 2026 | `docs/faithfulness_llm_prompt.md` |
| `data/faithfulness_v2_llm.csv` | same, not blind to the version (DECISIONS.md, 28 Nov) | 28 Nov 2026 | `docs/faithfulness_v2_llm_prompt.md` |

- Another model family than Gemini (the judge and the explanation writer).
- Labelled from the prompt files only: the judge's scores (`results/judge/sets.csv`)
  and the blind key (`results/judge/validation_key.csv`) were not opened before
  the labels were written.
- Not pinned or cached like the pipeline's LLM calls (CLAUDE.md rule 2): these
  files are the record. Temperature could not be set.
- Caveat: this annotator also wrote the project's code and docs, so it is not
  independent of the project; it is independent of Gemini.
- Consistency rule applied to the intros: an intro claim contradicted by the
  shown information (e.g. "five sparkling wines" when one is shown as a
  Cabernet) is *no*; an intro that only overstates is *partly*.
