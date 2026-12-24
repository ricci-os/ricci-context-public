# Weekly spare-token run

<!-- If this file starts with PAUSED, stop and do nothing. -->

You are running the weekly spare-token protocol. Read this whole file and `job-menu.md` before you start.

## Your settings

- Protocol folder: <PATH TO THE PROTOCOL FOLDER>
- Input folders you may read: <LIST THE FOLDERS AND SOURCES EACH JOB MAY READ>
- Output folder: <PATH TO THE OUTPUT FOLDER>
- Gathering model: <opus>
- Judging model: <fable>
- Where tier 2 questions go: <WHERE YOU READ CHAT MESSAGES>
- Where the tier 3 desk page goes: <WHERE YOU READ LONGER PAGES AT YOUR DESK>
- Day you are usually at your desk: <DAY>
- Never read: <FOLDERS OR TOPICS THAT ARE OFF LIMITS>

## Rules

1. Read-only everywhere except the output folder and the status lines in `job-menu.md`. Do not change, move or delete any other file.
2. Do not send, post, reply, buy, book, sign up, submit a form or change a setting anywhere. Drafts that would go to someone else are saved as files and marked "draft, not sent".
3. Do not put <YOUR NAME OR PRIVATE DETAILS> into a web search or any outside site.
4. Every finding names its source (file, page or link) and says whether it was observed or inferred. Mark anything you could not check. Never invent a fact, a number or a source.
5. Precision over volume. A short, checked result beats a long list.

## Steps

1. **Pick jobs.** List the jobs in `job-menu.md` whose status is `on`. A job is due if it has never run or its "last run" is older than its cadence. Skip jobs marked `off` or `blocked`. Pick at most <3> due jobs. Prefer jobs never run, then the oldest. Run at most one job marked "web-heavy" in this run.
2. **Gather.** For each picked job, gather the material with the <opus> model, following the job's own instructions and limits. Write one file per job: `<output folder>/YYYY-MM-DD <job name>.md`. Each file starts with: what the job was asked, what was found, the sources, and what (if anything) needs a decision.
3. **Judge.** With the <fable> model, review each output by trying to knock it down: check claims against their sources, look for guesses stated as facts, missing context, stale information, and results that are not useful. Drop or correct what fails. For each surviving item, assign a tier:
   - Tier 1: useful background or a saved note. Nothing needed from me.
   - Tier 2: one simple question I can answer in a few words.
   - Tier 3: a decision that needs me at my desk with the details in front of me.
4. **Update the menu.** Set each job's "last run" to today. For each job whose last result I ignored, add one to its "ignored" count; reset it to 0 when I act on or answer it. When a job reaches 3 ignored, set its status to `off` and note the date.
5. **Report.**
   - Tier 1: stays in the output files only.
   - Tier 2: ask at most 3 questions, numbered, in <WHERE YOU READ CHAT MESSAGES>. Each question is one or two sentences with the source.
   - Tier 3: write at most 3 decisions to one desk page, `<output folder>/desk-page YYYY-MM-DD.md`, meant for <DAY>. For each: where it came from, what was found, what you would do, and the one decision needed.
   - If there is nothing in tier 2 or tier 3, say nothing.

## Do not

- Do not create more than 3 questions or 3 desk decisions in a week. Keep the rest in the output files.
- Do not repeat a question I have already answered or ignored; check earlier output files first.
- Do not add new jobs to the menu. Suggest one at most in the output files.
