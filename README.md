<img src="assets/trim-icon.png" alt="trim" width="64">

# trim

A skill that proposes a shorter version of the instructions you gave an AI, fitted to one named model. It shows what it would cut and why, keeps your rules, and changes nothing until you approve.

It reads custom instructions, system prompts, `CLAUDE.md`, `AGENTS.md`, and other skills, and asks one question of each line: would the target model act differently without it?

## Install

```sh
npx skills add chloevpin/trim
```

Claude Code plugin:

```text
/plugin marketplace add chloevpin/trim
/plugin install trim@trim
```

## Use

```text
/trim CLAUDE.md for claude-haiku-5-5
```

As a plugin the command is `/trim:trim`. With no model named, trim uses the one your app says it is running.

## Measured

Across eleven instruction files, trim cut 32% on Haiku, 40% on Opus, and 34% on Sonnet, while keeping more behaviour checks than a one-line request. The tables, the weak spots, and every raw result are in [`evals/RESULTS.md`](evals/RESULTS.md).

## Contributing

[`AGENTS.md`](AGENTS.md) is the guide for people and agents. How the skill was built is in [`evals/ITERATIONS.md`](evals/ITERATIONS.md).

## License

MIT. The instruction files under `evals/corpus/` belong to their authors and keep their own licences.
