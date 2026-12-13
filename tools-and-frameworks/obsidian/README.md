# Obsidian: harness rules for agents, and Matt's setup

> **Use:** Load this file as standing rules whenever an agent writes notes in, or talks to Matt about notes in, an
> Obsidian vault on his machines. To set up a new Mac (personal or work) the same way, follow **Set up a new Mac**
> below; the [kit](kit/) is the source of the tools.

## Provenance

| Field | Value |
| --- | --- |
| Source | Matt's messages in a Claude Code session on his desktop Mac, 2026-12-13 (verbatim below) |
| Promoted | On Matt's word, 2026-12-13: "Can … ricci-context-public have this info instead? So that i can just grab it from anywhere" |
| What is not here | His vault's contents and folder names, machine names, personal paths, credentials, or the private rules for his personal task manager and messaging |

### Matt's words (verbatim, 2026-12-13)

> "At the very top level of how this whole system works on the local file system, can you always index toward
> Obsidian being the way that I read and write in here?"

> "It'd be great if the docs are links that I can click into via Obsidian."

> "Update skills and behaviors so that whenever you're talking to me about a file or whatever, you can just open it
> in Obsidian."

> "Honestly even just clickable links in the window is good, since I'm often interacting with the cli version in a
> remote browser window (or easily can open it if I prefer to) but then using judgement calls when it makes sense
> just to open. So it can often err on opening up a page to show me a thing, or just showing a link. When in doubt,
> it could do both?"

> "Index + README notes, with maybe some kind of top level note to re-write pages to this format whenever they're
> being touched anyway?"

> "Both worked! "Markdown link …" is the prettier one to work with"

> "It keeps overwriting the open tab, though. Can you have it automatically open as a new tab?"

Asked how to write links between notes, he chose **full path + label** over short names.

Editorial note: the rules and setup below are operational restatements for agents. They are not Matt's verbatim
prose and must not be presented as quotations from him.

---

## Harness rules

### Showing Matt a note in chat

1. Every vault note named in a reply is a **clickable link**, never a bare backtick path:
   `~/ricci-os/bin/obs-open --chat "<path>"` prints `[Label](http://127.0.0.1:8788/open?…)`.
2. Use the http form in chat. Terminal.app and the Claude Code Remote Control page do not click through
   `obsidian://` links (tested 2026-12-13: neither the markdown form nor the bare URI opened). The `obs-bridge`
   helper turns the http click into "open in Obsidian" on that Mac. Prefer the markdown form to a bare URL.
3. Also **open** the note (`obs-open "<path>"`) when seeing it is the point of the reply, such as a note just
   written for him to read. When in doubt, do both. Open one or two notes at most, never every file touched.
4. Every open happens in a **new tab**; never replace the tab Matt is reading.

### Links inside a vault note

5. Link another note in the same vault as `[[full/path/from/vault/root|Label]]`, and escape the pipe inside a
   table: `[[path\|Label]]`. Use the full path because many notes share a name (`README`).
6. A note in a different vault gets a markdown `obsidian://` link (`obs-open --md`). A wikilink cannot cross vaults.
7. Backticks stay for things that are not notes: shell commands, paths outside a vault, IDs, folders.
8. **Touch rule:** an agent that edits a note for any reason also converts that note's backtick vault paths:
   `~/ricci-os/bin/vault_links.py apply --touch --files "<note>"`, then `verify --obsidian`.
9. Files written for agents (`CLAUDE.md`, `AGENTS.md`, `SKILL.md`, generated exports) keep backtick paths.
10. Never rename or move a note to make a link work. Other systems reach notes by path.

### Obsidian CLI

11. Read-only: `links`, `backlinks`, `unresolved`, `search`, `read`, `tabs`. Never `move`, `rename`, `delete`,
    `create`, `append`, `prepend`, `property:set`, `plugin:*`, `theme:*` or `eval`.
12. Always pass `vault=<name>`. Inside a shell loop, give it `< /dev/null`, because it reads stdin and swallows
    the loop's input.

### Where links can't open

13. On a phone, or in chat apps, email or anything else that leaves the Mac, give the note's title and path in
    plain text. Neither link form opens there.

---

## Matt's Obsidian settings

Captured from his main vault on 2026-12-13. The JSON files are in [kit/settings/](kit/settings/).

| Setting | Value |
| --- | --- |
| Version | 1.15.1 (installer 1.12.7) |
| Appearance | Follows the system (dark), default theme, accent `#6d29d9`, ribbon shown |
| Files and links | Attachments in `zAssets/`; **Automatically update internal links: on** |
| Templates | Core Templates plugin, folder `zAssets/Templates` |
| Editor | Line numbers off |
| PDF export | Letter, margin 0, file name not included |
| Core plugins on | Files, Search, Quick switcher, Backlinks, Outgoing links, Tags, Canvas, Page preview, Daily notes, Templates, Note composer, Command palette, Slash commands, Word count, Outline, Bookmarks, File recovery, Bases, Publish |
| Core plugins off | Graph, Footnotes, Properties, Sync, Slides, Audio recorder, Workspaces, Random note, Unique note creator, Markdown importer, Web viewer |
| Community plugins | Natural Language Dates (`nldates-obsidian`) |
| Command line interface | On |

## The kit

| File | What it does |
| --- | --- |
| [`obs-open`](kit/obs-open) | Opens a note in Obsidian in a new tab and prints its chat link. `--chat` prints only the link; `--md` prints an `obsidian://` link; `--print` prints the bare URI. It finds the vault from Obsidian's own vault list |
| [`obs-bridge.py`](kit/obs-bridge.py) | A launchd service on 127.0.0.1:8788. It turns `http://127.0.0.1:8788/open?vault=…&path=…` into "open in Obsidian" and only opens files inside a registered vault |
| [`vault_links.py`](kit/vault_links.py) | `scan` / `apply` / `verify` for converting backtick paths to links. `verify --obsidian` uses Obsidian's own resolver. Which vault it works on, and which folders it must never rewrite, come from `~/ricci-os/config/vault_links.json` (or `VAULT_LINKS_VAULT=<path>`) |
| [`com.ricci.obs-bridge.plist.template`](kit/com.ricci.obs-bridge.plist.template) | The launchd job; the installer fills in the home folder |
| [`install.sh`](kit/install.sh) | Installs all of the above. Re-runnable: a file that's already identical prints `same`, and a file you've changed is never overwritten |

## Set up a new Mac

1. Install Obsidian and open each vault (**Open folder as vault**).
2. Settings → General → Advanced → **Command line interface: on**.
3. Make sure `python3` runs (Apple's Command Line Tools version is enough).
4. Get the kit and run it, naming any vault that should get Matt's settings:
   ```
   git clone --depth 1 https://github.com/ricci-os/ricci-context-public.git ~/ricci-context-public
   bash ~/ricci-context-public/tools-and-frameworks/obsidian/kit/install.sh --vault "<vault path>"
   ```
5. `obsidian plugin:install id=nldates-obsidian enable vault=<vault name>`
6. Tell `vault_links.py` which vault to work on by creating `~/ricci-os/config/vault_links.json`:
   ```
   {"vault": "~/path/to/vault", "skip_prefixes": ["4 - Archive/"]}
   ```
   List in `skip_prefixes` any folder it must never rewrite (archives, media, anything recovered by diff).
7. Put the harness rules above into the machine's agent brief (`~/.claude/CLAUDE.md`), or point the brief at this
   file. Name the machine's vaults there.
8. Checks:
   - `curl -s http://127.0.0.1:8788/health` prints `ok`.
   - Click a link from `~/ricci-os/bin/obs-open --chat "<a note>"`: the note opens in a new tab.
   - `obsidian version` works.

On a work machine, install only the kit and these rules. Matt's personal context does not belong there.
