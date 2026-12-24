# Weekly spare-token protocol for Claude Code

A small weekly routine that spends spare Claude Code allowance on a few useful jobs, checks its own results, and stays quiet unless something needs you.

## Provenance

| Field | Value |
| --- | --- |
| Drafted by | An AI assistant, for Matt Ricci. This is not Matt's prose and must not be quoted as his. |
| Published | On Matt's word, 2026-12-24 |
| What is not here | His own job list, clients, properties, employer, machine names, paths, or credentials |

This is a blank version. An agent setting it up should fill in the blanks with the person whose machine it is, and keep that filled-in copy private.

## What it is

Once a week, Claude Code runs two or three small jobs from your job menu. Each job reads and researches only, and writes one dated note. One model gathers the material (Opus by default). A second model (Fable by default) judges each result by trying to knock it down: wrong facts, missing sources, guesses stated as facts, or nothing useful.

Results are sorted into three tiers:

1. **Quiet work.** Notes and background. Saved to the output folder. Never brought to you.
2. **Simple questions.** At most three a week, asked in chat, each answerable in a few words.
3. **Desk decisions.** At most three, collected on one page for a day you are at your desk.

Other rules:

- A job whose results you ignore three times in a row stops until you turn it back on.
- Nothing is sent, posted, bought or changed for anyone without your yes.
- At most one web-heavy job per run.
- If nothing needs you, you hear nothing.
- Start with two or three jobs. Add more only after two weeks in which the results were useful.

## Files

| File | Purpose |
|---|---|
| `brief.md` | The instructions for one weekly run. Fill in the blanks marked `<LIKE THIS>`. |
| `job-menu.md` | Your list of jobs. Copy the template and keep the ones you want. |

## Setup

1. Make a folder for the protocol, for example `weekly-protocol`, and put `brief.md` and `job-menu.md` in it. Create an `output` folder next to them.
2. Fill in every `<LIKE THIS>` blank in both files: where inputs live, where output goes, which jobs are on, and where tier 2 and tier 3 results should reach you.
3. Do one run by hand and read the output before you schedule anything. From inside the protocol folder, the read-only version is the command below. If the input folders you listed in `brief.md` are outside the protocol folder, add each one with `--add-dir <FOLDER>`; in restricted mode the run can read only its own folder and the folders you add. Folders added this way can also be written to, so the brief's rule against changing input files is what protects them, not the flag. Restricted mode also ignores your settings files, so if a model alias does not resolve, pass the full model name.

   ```
   claude -p "Follow brief.md in this folder." \
     --model opus --restricted --strict-mcp-config --disallowedTools "mcp__*" \
     --tools "Read,Grep,Glob,Write,Edit,WebSearch,WebFetch" \
     --permission-mode dontAsk --allowedTools "Write,Edit"
   ```

   Keep the prompt first: placed after a tool list, it gets read as a tool name. To save the answer to a file, add `> output/run-log.txt` at the end.
4. If the hand run looks right, schedule it weekly: a local scheduled task in the Claude Code desktop app (runs on your machine, only while the app is open and the machine is awake), a cloud scheduled task (only if your files are reachable from there), or your system's own scheduler (cron or launchd) calling the command above. Whichever you use, the run needs the same limits as step 3.

### Using two models

The command starts on the gathering model. For the judging step, run the judging model separately on the gathered files, with the same limits:

```
claude -p "Do step 3 (Judge), step 4 and step 5 of brief.md on the files this week's run wrote to the output folder." \
  --model fable --restricted --strict-mcp-config --disallowedTools "mcp__*" \
  --tools "Read,Grep,Glob,Write,Edit" --permission-mode dontAsk --allowedTools "Write,Edit"
```

If you run it in one session instead, the session can hand the judging step to a subagent on the other model, but only if `Agent` is added to `--tools`. Check with `/tasks` which model the subagent used.

## Keeping it read-only

- `--restricted` removes the built-in tools that run commands or code, keeps the file tools inside the folders the run was started in, and ignores your user, project and local settings files. It needs Claude Code v2.1.248 or later.
- `--tools` lists the only built-in tools the run may use. Leave out `Write` and `Edit` if you want the answer only as text.
- `--permission-mode dontAsk` denies anything that would otherwise ask for approval. `--allowedTools "Write,Edit"` lets it save notes; because the run is restricted, those writes stay inside the protocol folder.
- `--strict-mcp-config` skips the MCP servers in your configuration, and `--disallowedTools "mcp__*"` removes every MCP tool from the run.

**Warning:** limiting the built-in tools does not by itself cut off connected services. Email, calendar, chat, task and drive connections can still be reachable through MCP servers or connectors unless you switch them off with `--strict-mcp-config` and deny them with `--disallowedTools "mcp__*"`. A scheduled task set up in an app may not pass these flags, so check its settings, and after the first run look at what it touched. Treat the brief's "read-only" rules as instructions, not as a lock.

## How to stop it

- **Pause everything:** pause or delete the scheduled task, or add a first line `PAUSED` to `brief.md`. The brief tells the run to stop when it sees that.
- **Stop one job:** set its status in `job-menu.md` to `off`.
- **Remove it:** delete the protocol folder and the scheduled task.

## Licence

Text is CC BY 4.0. Commands are MIT. See [LICENSE.md](../../LICENSE.md).
