# Commit instructions

Use emoji-style Conventional Commits.

## Format

```text
<emoji> <type>(<scope>): <subject>

<body, only when needed>

Co-Authored-By: <model that wrote the change> <address>
Co-Authored-By: <model that reviewed it> <address>
```

The second co-author line is only there when a different model reviewed the work. Fill in the model name and address exactly as the session's attribution instruction gives them, and never leave the placeholders in.

Examples:

```text
✨ feat(export): add pdf download
🐛 fix(search): keep results in typed order
♻️ refactor(core): read settings in one module
📝 docs(readme): shorten setup steps
⬆️ upgrade(deps): update build tools
```

## Subject

- Lowercase, imperative, no period at the end.
- At most 50 characters. The whole first line is at most 72 characters.
- One logical change. Do not join two changes with `and`, `;`, `&` or `/`.
- Say what changed in general words a reader understands, for example `add font picker for poster text`. Do not list functions, files or steps.

## Body

- Leave the body out when the subject says enough.
- Add one for a complex change: what changed and the technical reason, in a few short lines.
- Keep private context out of it: nothing from conversations, no names, no business reasons.

## Co-authors

- A commit written with an AI model ends with one `Co-Authored-By` line per model that contributed, with the model's name and address.
- A review is not required. If another model did review the work, for example after a subagent wrote it, both are listed: two lines.

## Emojis and types

- Use only the emojis listed here, each with its own type.
- Ask before using an emoji or a type that is not listed.
- Use `chore` only when no other type fits.

Code changes:

- `✨ feat` new feature
- `🐛 fix` bug fix
- `⚡ perf` performance improvement
- `♻️ refactor` restructure without a change in behavior
- `🎨 style` formatting only
- `🖌️ ui` visual change without a change in logic
- `♿ access` accessibility improvement
- `🌐 lang` translations and localization
- `🔒 sec` security change
- `🔗 api` API contract change
- `🧪 test` add or update tests

Documentation and content:

- `📝 docs` files about the repository: README, contributing guide, agent files, code comments
- `📚 guide` documentation for users: help pages, tutorials, manuals
- `⚖️ legal` license, legal pages, policies
- `🧩 examples` sample code and snippets
- `🎯 demo` demo and playground updates
- `🌱 spec` specs, plans, architecture documents

Tooling:

- `🔧 chore` maintenance that fits no other type
- `🔨 config` project, editor and tool configuration
- `🏗️ build` build system and bundling
- `💚 ci` continuous integration
- `🐳 docker` containers
- `⚙️ infra` infrastructure and operations
- `🚀 deploy` deployment
- `🔖 release` version and release notes
- `📦 pack` package metadata and distribution
- `⬆️ upgrade` dependency upgrade
- `⬇️ downgrade` dependency downgrade
- `🔑 key` key and token handling (never commit secrets)

Repository:

- `🎉 init` first commit of a project or of a new part
- `😸 git` git settings such as ignore rules
- `🔀 merge` merge commit
- `⏪ revert` revert an earlier commit
- `🚚 move` move or rename files
- `🗑️ del` remove files or code

## Scopes

The scope is the area that changed. Use the name of the feature first, for example `export`, `search` or `poster`. Use a general scope only when the change belongs to no feature. A scope that is not listed below is fine when it names the part of the project that changed.

General scopes:

- Project: `core`, `config`, `deps`, `build`, `release`, `agents`, `tests`, `security`
- Frontend: `ui`, `ux`, `theme`, `styles`, `settings`, `a11y`, `router`
- Backend: `api`, `auth`, `db`, `cache`, `queue`, `service`, `worker`, `schema`, `migration`, `validation`, `middleware`
- Infrastructure: `ci`, `docker`, `infra`, `hosting`, `monitoring`, `logging`
- Content: `readme`, `docs`, `legal`, `i18n`, `seo`, `assets`
- Platform: `web`, `mobile`, `desktop`, `cli`

## Project-specific types

Types that exist only in this project. Add one only for work that is unique to the project and fits no type above. Each needs its own emoji.

None yet.

## Not valid

```text
✨ feat(api): add login; fix logout
🐛 fix(core): fix bug and update docs
🔧 chore(deps): Update deps.
```

## Check before committing

- Does the emoji match its type in the list?
- Is the subject at most 50 characters and the first line at most 72?
- Is it one logical change?
- Is the body needed, and free of private context?
- Are the co-author lines there?
