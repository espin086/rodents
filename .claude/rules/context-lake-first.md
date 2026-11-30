# Context lake, when the project has one

`context-lake/` is a plain folder for a project's design memory: decisions, rules, templates,
prior art. It may be empty, and that is normal. Whether and how to fill it is the project's
choice (copy pages in, or keep a lake elsewhere and point agents at it).

When `context-lake/README.md` exists, read it as the index before deciding anything about
architecture, naming, data, security, or process. Follow only the links that match the task,
and cite the page path in your reasoning and in the PR body. If the lake has no answer, decide,
then record the decision in the proposal or a lake page in the same PR.
Never paste lake pages wholesale into prompts or files; link them.

When the folder holds only `.gitkeep`, use local docs and specs and say the project has no
lake pages. Do not claim conformance to pages that do not exist.
