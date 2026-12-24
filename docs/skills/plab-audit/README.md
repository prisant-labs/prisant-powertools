# plab-audit

**Version:** 1.1.2
**Source:** [`skills/plab-audit/`](../../../skills/plab-audit/)

Audit a repository, and get back a folder of five files that tell you what the repository is and is worth, what is wrong with it, and what to do next, in order. Every problem it reports names a file, and every item on the list of what to do cites a problem. Every option and rule is in the [reference](reference.md), real runs are in the [examples](examples.md), and the reason for its main rule is in [how the audit works](how-it-works.md).

The skill runs only when you type its name. It never fires on its own, and it edits no file of the repository it audits. It writes only into its own bundle folder, though a tool that it runs there can leave a cache folder behind.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Open Claude Code in a folder that is outside the repository you want to audit. The skill writes into the folder where you start, and the harness may write there too.

2. Type the path of the repository:

   ```text
   /plab-audit ../some-repo
   ```

3. Wait. A full audit of a small repository took about eight minutes in the [examples](examples.md). A large one takes longer, because the skill reads and runs checks as it goes.

4. Read the reply. It gives the main result, a table of findings and where the bundle is. The bundle is the folder `_output/plab-audit/<repo>_<YYYY-MM-DD>/`, under the folder where you started.

5. Open `README.md` in the bundle first. It holds the verdict and the order in which to take the work. Then read `findings.md` for the evidence and `roadmap.md` for the plan.

If the default folder would lie inside the repository you audit, and that repository does not ignore it, the skill stops and asks for `--out`. It will not write into a repository it audits.

### Common ways to start it

```text
/plab-audit ../some-repo --appraise
/plab-audit ../some-repo --audit --roadmap
/plab-audit ../some-repo --type=generic
/plab-audit ../some-repo --lens=docs --out _output/review
```

The first gives only the appraisal, which is cheap and tells you whether the full audit is worth running. The second skips the appraisal. The third overrides the type that the skill detects, for a repository that does not fit. The fourth judges documentation, and puts the bundle where you say.

## When to use it

- You must decide what to do next in a repository, and want the list ordered by evidence and not by what you remember best.
- You have inherited a repository, or come back to one after months, and need to know what it is and what is wrong with it.
- You want a second, structured opinion on a backlog you already have.
- You want to know whether a repository is worth keeping. Run `--appraise` first.

## When to use something else

| You want | Use |
|---|---|
| To scan dependencies for known problems | `cargo audit`, `npm audit` or their equivalents. The skill runs them where they exist and records the exit code, and does not replace them |
| A second model's review of one document | [`/plab-ai-review`](../plab-ai-review/README.md) |
| Stale statements in your documentation, corrected | [`/plab-docs-refresh`](../plab-docs-refresh/README.md) |
| A dated status of one repository, and what waits on you | [`/plab-current-status`](../plab-current-status/README.md) |
| To ship a finished branch | [`/plab-ship`](../plab-ship/README.md) |

The skill is also the wrong tool for anything about an audit log or audit trail as a feature of a program. The word means something else there.

## How to tell it worked

- The bundle holds five files: `README.md`, `appraise.md`, `findings.md`, `roadmap.md` and `evidence.md`. A single mode gives fewer. `--appraise` alone gives `appraise.md` and `evidence.md`. `evidence.md` is always there.
- The reply says that `bundle-check.py` exited 0. You can run it yourself from the plugin's folder, here on the sample that ships with it. The [README](../../../README.md#-quick-start) says where the plugin's folder is.

  <!-- expect: CLEAN: canary proved -->
  ```bash
  python skills/plab-audit/scripts/bundle-check.py skills/plab-audit/examples/sample-bundle
  ```

  ```text
  gate self-test: PASS (8 rules proved against 11 canaries, including both halves of R6 and three ways for R8's closing section to be wrong, plus four anti-canaries: a well-formed bundle with no appraise.md, a legitimate appraise-only partial, a full bundle with appraise.md, and an unnumbered closing heading; and an absent-directory BROKEN case)
  CLEAN: canary proved, skills/plab-audit/examples/sample-bundle satisfies every structural rule.
  ```
  <!-- ran: exit 0, matched -->

  Replace the sample's folder with your own bundle.

- The repository you audited has no changed files. If `git status` there shows an untracked `__pycache__/`, a tool that the audit ran left it, and you can delete it.
- `evidence.md` says what was read, what was sampled and what was skipped. An audit that claims to have read everything in a large repository is not believable.

A short bundle is a result. If the audit finds little, and says so, that is the honest answer. Keep the repository's decision records where the skill can find them from its root, because the audit can only reconcile against what it finds.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The skill stops and asks for `--out` | The default folder is inside the repository you audit, and the repository does not ignore it. Git exit code 128, for a folder that is not a Git repository, gives the same stop | Start the audit from another folder, or give `--out <path>` |
| The type is `generic`, and the repository is a plugin or a Tauri app | The skill looks for `library.json`, `.claude-plugin/plugin.json`, `src-tauri/` or `tauri.conf.json` at the root | Give `--type=agent-plugin` or `--type=tauri` |
| `evidence.md` lists a tool with an exit code of 127 | The tool is not installed. The audit records a gap and does not guess | Install the tool and run again, or accept the gap |
| `bundle-check.py` prints `FINDINGS` and a rule such as R6 | A file of the bundle broke a structural rule | Fix what the message names, and run the check again. See [the examples](examples.md#how-to-fix-a-bundle-that-the-check-rejects) |
| `bundle-check.py` prints `BROKEN`, and exit code 2 | The checker could not look, or could not prove its own rules | Fix the cause it names. Never read exit 2 as clean |
| The audit has no withdrawn candidates | The repository records no decisions, or the step was skipped | `evidence.md` has a table of decision records. Check that it says `Absent` for what is absent |
| A file appeared in the audited repository | The harness wrote there, or the auditor's own command did. The audit should say so | Delete it, and start the next audit from another folder |

The skill comes with the `prisant-powertools` plugin, so there is nothing to install on its own.
