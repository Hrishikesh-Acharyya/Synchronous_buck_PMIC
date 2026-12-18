#!/usr/bin/env python3
#
# Filename:         shadow_model.py
#
# File Description: The AI step that writes an independent model of one
#                   module - a shadow model - from its extracted contract
#                   alone (make contract), and runs it beside the real RTL in
#                   the differential harness (tools/shadow), under the rules
#                   in tasks/shadow_model/RULES.md. The agent sees the
#                   contract, the harness API, the unit's interface as built
#                   and the stimulus profile; never the RTL, the checker or
#                   the testbench. It writes one file, out/models/<unit>_model.py,
#                   in a scratch folder. Nothing in the repository changes.
#
#                   The flow, one command per step (each is a make target):
#                     run      make shadow          the agent writes the model;
#                                                   the harness compares it with
#                                                   the RTL; the agent fixes or
#                                                   explains every divergence
#                     recheck  make shadow_recheck  the checks and the harness
#                                                   again, no AI, after a hand
#                                                   edit of the scratch model
#                     load     make shadow_load     a kept run back into scratch,
#                                                   checked at once, no AI
#                     show     make shadow_show     the summary, the model, the
#                                                   divergences
#                   There is no promote step: the model is evidence, not part
#                   of the design, and a divergence the agent explains as a
#                   design bug or an ambiguity in the contract is a candidate
#                   change request for the designer, listed in the summary.
#
#                   It is built on close_gaps.py and expand_checkers.py and
#                   uses their pieces: the permission settings, the agent
#                   command (named by the same environment variable as for
#                   every AI step, see triage_mutants.py), the contract
#                   check, the repository hash and the evidence record.
#
#                   One run is up to MAX_ROUNDS requests. After each one:
#                     1. only out/models/<unit>_model.py was written
#                     2. the RTL, checkers and testbenches are unchanged
#                     3. the model is plain computation (model_check static)
#                     4. it imports, builds, resets and steps in an isolated
#                        interpreter, answering exactly the unit's outputs
#                     5. the answer quotes every clause exactly from the
#                        contract, with unique ids
#                   A request that fails 1-5 is asked again, shown why. One
#                   that passes is run in the harness, then:
#                     6. the harness ran every configured seed for the
#                        configured clocks and the model never broke
#                     7. every divergence class of the run is in the answer
#                        as design_bug (citing a listed clause, quoted from
#                        the contract) or contract_ambiguity (quoting the
#                        unclear words from the contract); a class still
#                        diverging that is called model_error, or not named
#                        at all, is unexplained
#                   A run with unexplained classes is asked again, shown the
#                   divergences, to fix the model or classify them.
#
#                   Usage: shadow_model.py run     --modules m [--seeds N] [--cycles N]
#                                                  [--model N] [--effort E] [--dry-run]
#                                                  [--no-record]
#                          shadow_model.py load    --modules m --from <evidence/ai_runs folder>
#                          shadow_model.py recheck --modules m [--run NAME] [--seeds N] [--cycles N]
#                          shadow_model.py show    --modules m [--run NAME]
#
# Global variables: REPO, TASK, WORK, SHADOW, MAX_ROUNDS, FINDINGS, HASHED,
#                   PROMPT_DIVERGENCES - see below

import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import close_gaps as C  # noqa: E402
import expand_checkers as E  # noqa: E402

T = C.T

# REPO: the repository root
REPO = C.REPO
# TASK: the task folder - rules, instructions and output schema
TASK = HERE.parent / "tasks" / "shadow_model"
# WORK: where the scratch workspaces go, in build/ which git ignores:
#       WORK/<unit>/<run>/{agent,harness,record}
WORK = REPO / "verif_automation" / "build" / "shadow_model"
# SHADOW: the differential harness
SHADOW = REPO / "verif_automation" / "tools" / "shadow"
sys.path.insert(0, str(SHADOW))
import model_check as M  # noqa: E402
import run_shadow as H  # noqa: E402
import stimulus as S  # noqa: E402

# MAX_ROUNDS: requests per run - the first, and up to three more, each shown
#             what the gate refused or the divergences left unexplained
MAX_ROUNDS = 4
# FINDINGS: the verdicts that explain a divergence still present
FINDINGS = ("design_bug", "contract_ambiguity")
# PROMPT_DIVERGENCES: characters of the divergences report put in a prompt
#                     (the whole report is in ref/divergences.md)
PROMPT_DIVERGENCES = 30000
# HASHED: the repository folders that must not change during a run
HASHED = ("rtl-systemverilog", "rtl-verilog", "sva", "tb")


def norm(text):

    """Purpose: Text with its whitespace collapsed, for an exact-quote check."""
    return " ".join(str(text).split())


def contract_text(agent, unit):

    """Purpose: Every text of the contract given to the agent, whitespace collapsed, as one string."""
    ref = agent / "ref" / "contract"
    rec = json.loads((ref / f"{unit}.json").read_text())
    parts = [rec.get("description", ""), rec.get("global_variables", "")]
    parts += [x.get("description", "") for x in rec.get("parameters", []) + rec.get("ports", [])]
    if (ref / f"{unit}.md").exists():
        parts.append((ref / f"{unit}.md").read_text())
    return " \n ".join(norm(p) for p in parts)


def write_settings(path, agent, run_dir, unit):

    """
    Purpose: The run's permission settings: those of the other writing tasks
             (close_gaps.write_settings: read the workspace, write only out/,
             no shell, no network, the RTL, checkers, testbenches and tools
             denied by name), and also every read of the repository's other
             folders, the other scratch runs, the suites' build folder and
             this run's harness build, which holds code generated from the RTL.
    """
    C.write_settings(path, agent, REPO)
    s = json.loads(path.read_text())
    deny = s["permissions"]["deny"]
    places = [run_dir / "harness"]
    places += [p for p in REPO.iterdir() if p.name != "verif_automation"]
    places += [p for p in (REPO / "verif_automation").iterdir() if p.name != "build"]
    places += [p for p in (REPO / "verif_automation" / "build").iterdir() if p.name != "shadow_model"]
    places += [p for p in WORK.iterdir() if p.name != unit]
    places += [p for p in (WORK / unit).iterdir() if p != run_dir]
    places.append(pathlib.Path(os.environ.get("TBBUILD") or pathlib.Path.home() / "build" / "sync_buck"))
    for p in places:
        rule = f"Read(/{p}/**)" if p.is_dir() or not p.exists() else f"Read(/{p})"
        if rule not in deny:
            deny.append(rule)
    path.write_text(json.dumps(s, indent=1))


def prepare(unit, run_dir, contract):

    """
    Purpose: Build the run's folders: agent/ (what the agent sees: the
             contract, the API, the interface and the profile; out/models/
             for its one file), harness/ (the harness runs) and record/.
             Probes the unit first, so the interface is the one built.
    """
    agent = run_dir / "agent"
    for d in ("ref/contract", "out/models"):
        (agent / d).mkdir(parents=True, exist_ok=True)
    (run_dir / "record" / "attempts").mkdir(parents=True, exist_ok=True)
    for name in (contract.name, contract.with_suffix(".md").name, "pmic_types_pkg.md"):
        if (contract.parent / name).exists():
            shutil.copy2(contract.parent / name, agent / "ref" / "contract" / name)
    shutil.copy2(SHADOW / "API.md", agent / "ref" / "API.md")
    ppath, profile = H.profile_of(unit)
    (agent / "ref" / "profile.json").write_text(json.dumps(profile, indent=1) + "\n")
    print(f"{unit}: building the unit in the harness, for its interface ...", flush=True)
    probe = H.run(unit, run_dir / "harness" / "probe")
    if not probe["ok"] or not probe["interface"]:
        sys.exit(f"{unit}: the harness could not build or probe the unit:\n" + "\n".join(probe.get("log_tail", [])))
    (agent / "ref" / "interface.json").write_text(json.dumps(probe["interface"], indent=1) + "\n")
    shutil.copy2(agent / "ref" / "interface.json", run_dir / "record" / "interface.json")
    shutil.copy2(agent / "ref" / "profile.json", run_dir / "record" / "profile.json")
    return agent, ppath


def model_path(agent, unit):

    """Purpose: The one file the agent may write."""
    return agent / "out" / "models" / f"{unit}_model.py"


def prompt_for(unit, agent, feedback):

    """
    Purpose: The prompt: the rules, the task with the contract, the API, the
             interface and the profile filled in, and - after the first
             request - what the gate refused or the divergences to explain.
    """
    ref = agent / "ref"
    md = ref / "contract" / f"{unit}.md"
    contract = md.read_text() if md.exists() else (ref / "contract" / f"{unit}.json").read_text()
    text = ((TASK / "RULES.md").read_text() + "\n---\n\n"
            + (TASK / "TASK.md").read_text().replace("{api}", (ref / "API.md").read_text())
            .replace("{interface}", (ref / "interface.json").read_text().strip())
            .replace("{profile}", (ref / "profile.json").read_text().strip())
            .replace("{contract}", contract).replace("<unit>", unit))
    if not feedback:
        return text
    kind, problems = feedback
    if kind == "refused":
        return text + ("\n## The previous request was refused\n\nYour model is still in `out/`. Fix it; do not start "
                       "again unless needed. The gate refused:\n\n" + "\n".join(f"- {p}" for p in problems) + "\n")
    div = (ref / "divergences.md").read_text()
    if len(div) > PROMPT_DIVERGENCES:
        div = div[:PROMPT_DIVERGENCES] + "\n\n... cut here; the whole report is in `ref/divergences.md`\n"
    return text + ("\n## The harness run of your model\n\nYour model is still in `out/` and your last answer in "
                   "`ref/previous_answer.json`. These divergence classes are not yet explained:\n\n"
                   + "\n".join(f"- {p}" for p in problems)
                   + "\n\nFor each class, fix the model (`model_error`) or classify it (`design_bug`, "
                   "`contract_ambiguity`), as the task says. Your answer replaces the last one: list every clause "
                   "again and every class below.\n\n" + div + "\n")


def gate_model(unit, agent, before_hash, answer):

    """
    Purpose: Gate steps 1-5, on what the agent wrote and answered, before
             the harness runs it. Returns the problems; empty when all pass.
    """
    out = agent / "out"
    allowed = f"models/{unit}_model.py"
    written = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    problems = [f"1. wrote a path that is not allowed: out/{w}" for w in written if w != allowed]
    if allowed not in written:
        problems.append(f"1. no model: out/{allowed} was not written")
    if C.sha_tree(*HASHED) != before_hash:
        problems.append("2. the repository's RTL, checkers or testbenches changed during the run")
    if problems:
        return problems
    problems += [f"3. out/{allowed} {p}" for p in M.static_problems(out / allowed)]
    if not problems:
        problems += [f"4. smoke test: {p}" for p in M.smoke_isolated(out / allowed, agent / "ref" / "interface.json")]
    problems += answer_problems(unit, agent, answer)
    return problems


def answer_problems(unit, agent, answer):

    """Purpose: Gate step 5: the clauses of the answer against the contract."""
    clauses = (answer or {}).get("clauses") or []
    if not clauses:
        return ["5. the answer lists no clauses: list every clause of the contract with its status"]
    problems, text = [], contract_text(agent, unit)
    ids = [c.get("id") for c in clauses]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        problems.append(f"5. clause ids listed twice: {', '.join(map(str, dup))}")
    for c in clauses:
        if not norm(c.get("text", "")) or norm(c["text"]) not in text:
            problems.append(f"5. clause {c.get('id')}: its text is not a quote from the contract: "
                            f"\"{norm(c.get('text', ''))[:120]}\"")
    return problems


def gate_divergences(unit, agent, answer, res, seeds, cycles, first):

    """
    Purpose: Gate steps 6 and 7, on one harness run. Returns (problems,
             unexplained classes, warnings).
    """
    s = res.get("summary")
    want = list(range(first, first + seeds))
    if not res["ok"] or s is None:
        why = "; ".join((s or {}).get("errors") or []) or " | ".join(res.get("log_tail", [])[-5:])
        return [f"6. the harness did not run to the end: {why}"], [], []
    problems, warnings = [], []
    if s["seeds_asked"] != want or s["seeds_run"] != want or s["cycles_asked"] != cycles or \
            any(s["cycles_run"].get(str(x)) != cycles for x in want):
        problems.append(f"6. the harness ran seeds {s['seeds_run']} x {sorted(set(s['cycles_run'].values()))} clocks, "
                        f"not seeds {want} x {cycles}")
    if s["errors"]:
        problems.append("6. the model broke in the harness: " + "; ".join(s["errors"]))
    entries = (answer or {}).get("divergences") or []
    names = [d.get("class") for d in entries]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        problems.append(f"7. divergence classes listed twice: {', '.join(dup)}")
    by = {d.get("class"): d for d in entries}
    ids = {c.get("id") for c in (answer or {}).get("clauses") or []}
    text = contract_text(agent, unit)
    unexplained = []
    for c, k in sorted(s["classes"].items()):
        d = by.get(c)
        why = None
        if d is None:
            why = "not in the answer"
        elif d.get("verdict") == "model_error":
            why = "called model_error, but it still diverges: fix the model, or classify it"
        elif d.get("verdict") not in FINDINGS:
            why = f"verdict {d.get('verdict')!r} is not one of model_error, design_bug, contract_ambiguity"
        elif d.get("clause") not in ids:
            why = f"cites clause {d.get('clause')!r}, which the answer does not list"
        elif not norm(d.get("contract_text", "")) or norm(d["contract_text"]) not in text:
            why = "its contract_text is not a quote from the contract"
        elif not norm(d.get("explanation", "")):
            why = "no explanation"
        if why:
            unexplained.append(c)
            problems.append(f"7. `{c}` ({k['count']} clocks, {k['episodes']} episodes): {why}")
    for c in sorted(set(by) - set(s["classes"])):
        if by[c].get("verdict") != "model_error":
            warnings.append(f"the answer classifies `{c}`, which did not diverge in this run")
    return problems, unexplained, warnings


def harness(unit, run_dir, agent, rec_dir, tag, seeds, cycles, first):

    """
    Purpose: One harness run of the model into run_dir/harness/<tag>; its
             report and summary are copied into the record and the report
             into ref/ for the agent. Returns the run's result.
    """
    print(f"{unit}: running the model beside the RTL ({seeds} seeds x {cycles} clocks) ...", flush=True)
    res = H.run(unit, run_dir / "harness" / tag, model_path(agent, unit), seeds, cycles, first)
    hdir = run_dir / "harness" / tag
    for f in ("divergences.md", "shadow_summary.json"):
        if (hdir / f).exists():
            shutil.copy2(hdir / f, rec_dir / "attempts" / f"{tag}_{f}")
    if (hdir / "divergences.md").exists():
        shutil.copy2(hdir / "divergences.md", agent / "ref" / "divergences.md")
        shutil.copy2(hdir / "divergences.md", rec_dir / "divergences.md")
    s = res.get("summary") or {}
    print(f"    harness: {'ran' if res['ok'] else 'FAILED'} in {res['secs']} s; "
          f"{len(s.get('classes', {}))} divergence class(es)", flush=True)
    return res


def latest(unit, name=None):

    """Purpose: The scratch run folder of a unit: the one named, else the newest."""
    runs = sorted((WORK / unit).glob("*_shadow_model")) if (WORK / unit).exists() else []
    if name:
        runs = [r for r in runs if r.name == name or r.name.startswith(name)]
    if not runs:
        sys.exit(f"{unit}: no shadow-model run in {WORK / unit}" + (f" named {name}" if name else ""))
    return runs[-1]


def new_run(unit):

    """Purpose: A fresh scratch run folder and the unit's contract, refused unless extracted at HEAD."""
    contract, crec = E.contract_of(unit)
    try:
        S.clock_and_reset(json.loads(contract.read_text()), H.profile_of(unit)[1])
    except ValueError as e:
        sys.exit(str(e))
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run_dir = WORK / unit / f"{stamp}_shadow_model"
    agent, ppath = prepare(unit, run_dir, contract)
    return contract, crec, run_dir, agent, ppath


def do_run(args):

    """
    Purpose: Ask the agent for the unit's shadow model, gate it, run it beside
             the RTL, have every divergence fixed or explained, and keep the
             run record and the evidence.
    """
    keep = not args.no_record and not args.dry_run
    for unit in args.modules.split(","):
        contract, crec, run_dir, agent, ppath = new_run(unit)
        rec_dir = run_dir / "record"
        seeds, cycles, first = H.size(json.loads((agent / "ref" / "profile.json").read_text()), args.seeds,
                                      args.cycles)
        write_settings(agent / "settings.json", agent, run_dir, unit)
        shutil.copy2(agent / "settings.json", rec_dir / "settings.json")
        cmd = E.agent_command(args.model, args.effort, agent / "settings.json", TASK)
        (rec_dir / "command.txt").write_text(" ".join(c if " " not in c and "{" not in c else repr(c) for c in cmd)
                                             + f"   < attempts/NN_prompt.txt   (run in {agent})\n")
        if args.dry_run:
            (rec_dir / "attempts" / "01_prompt.txt").write_text(prompt_for(unit, agent, None))
            print(f"{unit}: dry run - prompt, command and settings in {rec_dir}")
            continue
        before_hash = C.sha_tree(*HASHED)
        feedback, answer, models, spend, problems, facts = None, None, set(), [], ["no request made"], {}
        ran = {}
        for rnd in range(1, MAX_ROUNDS + 1):
            prompt = prompt_for(unit, agent, feedback)
            (rec_dir / "attempts" / f"{rnd:02d}_prompt.txt").write_text(prompt)
            print(f"{unit}: asking for the shadow model (request {rnd}) ...", flush=True)
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=agent, timeout=3600)
            except FileNotFoundError:
                sys.exit(f"'{T.CLAUDE}' not found - install the agent and log in, or point the agent command "
                         "variable at it (see ai/README.md)")
            except subprocess.TimeoutExpired:
                feedback, problems = ("refused", ["no answer within an hour"]), ["no answer within an hour"]
                continue
            (rec_dir / "attempts" / f"{rnd:02d}_response.json").write_text(p.stdout)
            result = T.read_response(p.stdout)
            models |= set(((result or {}).get("modelUsage") or {}).keys())
            u = (result or {}).get("usage") or {}
            spend.append({"attempt": rnd, "turns": (result or {}).get("num_turns"),
                          "cost_usd": round((result or {}).get("total_cost_usd") or 0, 3),
                          "tokens_in": sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                                 "cache_read_input_tokens")),
                          "tokens_out": u.get("output_tokens", 0)})
            answer = T.structured(result) if result and not result.get("is_error") else None
            if answer is None:
                problems = ["no structured answer: " + " ".join((p.stdout + p.stderr).split())[-200:]]
                feedback = ("refused", problems)
                if any(w in (p.stdout + p.stderr).lower() for w in ("usage limit", "rate limit", "not logged in")):
                    break
                continue
            (rec_dir / "answer.json").write_text(json.dumps(answer, indent=1) + "\n")
            shutil.copy2(rec_dir / "answer.json", agent / "ref" / "previous_answer.json")
            problems, facts = check(unit, run_dir, agent, rec_dir, f"{rnd:02d}", before_hash, answer, seeds,
                                    cycles, first)
            if "classes" in facts:
                ran = {k: v for k, v in facts.items() if k not in ("refused", "unexplained")}
                ran["harness_request"] = rnd
            if not problems:
                break
            feedback = (("diverged", problems) if facts.get("unexplained") is not None and
                        not facts.get("refused") else ("refused", problems))
        # a last request refused before the harness ran: the summary shows the last harness run there was
        facts = dict(ran, **facts) if "classes" not in facts else facts
        facts["spend"] = spend
        passed = answer is not None and not problems
        summary = finish(unit, run_dir, rec_dir, agent, answer, facts, problems, passed, models, seeds, cycles,
                         first)
        if keep:
            save(unit, run_dir, rec_dir, agent, contract, crec, answer, facts, models, ppath)
        print(summary)


def check(unit, run_dir, agent, rec_dir, tag, before_hash, answer, seeds, cycles, first):

    """
    Purpose: The whole gate on one answer: steps 1-5, then the harness and
             steps 6-7. Writes <tag>_gate.json to the record. Returns
             (problems, facts).
    """
    facts = {"seeds": seeds, "cycles": cycles, "first_seed": first}
    problems = gate_model(unit, agent, before_hash, answer)
    if problems:
        facts["refused"] = True
    else:
        res = harness(unit, run_dir, agent, rec_dir, tag, seeds, cycles, first)
        problems, unexplained, warnings = gate_divergences(unit, agent, answer, res, seeds, cycles, first)
        s = res.get("summary") or {}
        facts.update(unexplained=unexplained, warnings=warnings, harness_ok=res["ok"], harness_secs=res["secs"],
                     compares=s.get("compares"), dont_care=s.get("dont_care"), parameters=s.get("parameters"),
                     classes=s.get("classes", {}), harness_dir=str((run_dir / "harness" / tag).relative_to(run_dir)))
        if problems and not res["ok"]:
            facts["refused"] = True
    (rec_dir / "attempts" / f"{tag}_gate.json").write_text(json.dumps({"problems": problems, "facts": facts},
                                                                      indent=1) + "\n")
    print("    gate: " + ("passed" if not problems else f"{len(problems)} problem(s)"), flush=True)
    for x in problems:
        print("      - " + "\n        ".join(x.splitlines()[:6]), flush=True)
    return problems, facts


def finish(unit, run_dir, rec_dir, agent, answer, facts, failures, passed, models, seeds, cycles, first):

    """
    Purpose: Write the run's summary.md and the state file the later steps
             read. Returns the text to print.
    """
    clauses = (answer or {}).get("clauses") or []
    entries = (answer or {}).get("divergences") or []
    classes = facts.get("classes") or {}
    lines = [f"# Shadow model of `{unit}` - {datetime.date.today().isoformat()} - commit {C._commit()}", "",
             f"Scratch run: `{run_dir.name}`. Models: {', '.join(sorted(models)) or 'not reported'}. "
             f"Gate: **{'passed' if passed else 'FAILED'}**. Harness: seeds {first} to {first + seeds - 1}, "
             f"{cycles} clocks each"
             + (f", {facts.get('compares')} values compared, {facts.get('dont_care')} left undefined (None), "
                f"{facts.get('harness_secs')} s" if facts.get("compares") is not None else "") + ".", "",
             "| Clause | Source | Status |", "|---|---|---|"]
    lines += [f"| {c.get('id')} | {c.get('source', '')} | {c.get('status')} |" for c in clauses]
    for c in clauses:
        lines += ["", f"- {c.get('id')}: \"{norm(c.get('text', ''))}\" - {c.get('how', '')}"]
    lines += ["", "## Divergence classes in the last harness run"
              + (f" (request {facts['harness_request']})" if facts.get("harness_request") else ""), ""]
    if classes:
        lines += ["| Class | Clocks | Episodes | Seeds | Verdict | Clause |", "|---|---:|---:|---|---|---|"]
        by = {d.get("class"): d for d in entries}
        for c, k in sorted(classes.items()):
            d = by.get(c) or {}
            lines.append(f"| `{c}` | {k['count']} | {k['episodes']} | {', '.join(map(str, k['seeds']))} | "
                         f"{d.get('verdict', '**unexplained**')} | {d.get('clause', '-')} |")
    else:
        lines.append("None: the model and the RTL agree on every compared value." if facts.get("compares")
                     is not None else "The harness did not run the model.")
    found = [d for d in entries if d.get("verdict") in FINDINGS and d.get("class") in classes]
    if found:
        lines += ["", "## Candidate change requests for the designer - nothing was changed, the RTL stays the "
                      "specification until the designer decides", ""]
        for d in found:
            lines += [f"- `{d['class']}` - **{d['verdict']}**, clause {d['clause']}: \"{norm(d['contract_text'])}\". "
                      f"{norm(d['explanation'])}"]
    fixed = [d for d in entries if d.get("verdict") == "model_error" and d.get("class") not in classes]
    if fixed:
        lines += ["", "## Model errors the agent found and fixed during the run", ""]
        lines += [f"- `{d['class']}`: {norm(d['explanation'])}" for d in fixed]
    for w in facts.get("warnings") or []:
        lines += ["", f"Warning: {w}"]
    if answer and answer.get("note"):
        lines += ["", f"Agent's note: {answer['note']}"]
    if failures:
        lines += ["", "## Gate failures", ""] + [f"- {x}" for x in failures]
    if facts.get("spend"):
        lines += ["", "Agent use (API-equivalent cost, a subscription is not billed per token): " + "; ".join(
            f"request {x['attempt']}: {x['turns']} turns, {x['tokens_in']} in / {x['tokens_out']} out, "
            f"${x['cost_usd']}" for x in facts["spend"])]
    (rec_dir / "summary.md").write_text("\n".join(lines) + "\n")
    (run_dir / "state.json").write_text(json.dumps(
        {"unit": unit, "gate_passed": passed, "seeds": seeds, "cycles": cycles, "first_seed": first,
         "facts": facts, "findings": found}, indent=1) + "\n")
    nxt = (f"next: make shadow_show MODULE={unit}" if passed else
           f"the gate failed: the problems are in {rec_dir / 'summary.md'} (Gate failures). Run make shadow again, "
           f"or fix the model in {agent / 'out'} by hand and run make shadow_recheck MODULE={unit}")
    head = lines[:3] + [f"{len(classes)} divergence class(es), {len(found)} candidate change request(s), "
                        f"{len(fixed)} model error(s) fixed"]
    return "\n".join(head) + f"\nrun record: {rec_dir}\n{nxt}"


def save(unit, run_dir, rec_dir, agent, contract, crec, answer, facts, models, ppath):

    """Purpose: Keep the run in evidence/ai_runs/ with a ledger row: the record, the model, the contract."""
    clauses = (answer or {}).get("clauses") or []
    classes = facts.get("classes") or {}
    entries = {d.get("class"): d.get("verdict") for d in (answer or {}).get("divergences") or []}
    header = {"date": datetime.date.today().isoformat(), "commit": C._commit(), "task": "shadow_model",
              "agent": "the agent, non-interactive, writes only out/ in a scratch folder", "models": sorted(models)}
    dest = T.save_evidence(
        rec_dir, header,
        f"the contract of `{unit}` (extracted at {crec['extracted']['commit']}), the harness API, the unit's "
        f"interface and stimulus profile{' (' + ppath.name + ')' if ppath else ''}; no RTL, checker or testbench",
        f"a model of {len(clauses)} clauses ({sum(c.get('status') == 'modelled' for c in clauses)} modelled); "
        f"{facts.get('seeds')} seeds x {facts.get('cycles')} clocks: {len(classes)} divergence class(es) - "
        + (", ".join(f"{c} {entries.get(c, 'unexplained')}" for c in sorted(classes)) or "none")
        + f"; files in scratch run {run_dir.name}",
        "deterministic: only the model written, repository unchanged, plain computation, imports and steps in "
        "isolation, clauses quoted from the contract, every seed and clock run, every divergence class "
        "classified design_bug or contract_ambiguity with a quote from the contract")
    shutil.copytree(agent / "out", dest / "out", dirs_exist_ok=True)
    shutil.copy2(contract, dest / "contract.json")
    st = json.loads((run_dir / "state.json").read_text())
    st["evidence"] = str(dest)
    (run_dir / "state.json").write_text(json.dumps(st, indent=1) + "\n")


def do_recheck(args):

    """
    Purpose: The gate and the harness again on a scratch run's model, with no
             AI call - after a hand edit of the model, or with another run
             size. The run's state and summary are updated.
    """
    unit = args.modules
    run_dir = latest(unit, args.run)
    rec_dir, agent = run_dir / "record", run_dir / "agent"
    if not (rec_dir / "answer.json").exists():
        sys.exit(f"{run_dir.name} has no answer to check the model against")
    answer = json.loads((rec_dir / "answer.json").read_text())
    state = json.loads((run_dir / "state.json").read_text()) if (run_dir / "state.json").exists() else {}
    seeds, cycles, first = H.size(json.loads((agent / "ref" / "profile.json").read_text()),
                                  args.seeds or state.get("seeds"), args.cycles or state.get("cycles"),
                                  state.get("first_seed"))
    tag = "recheck_" + datetime.datetime.now().strftime("%H%M%S")
    problems, facts = check(unit, run_dir, agent, rec_dir, tag, C.sha_tree(*HASHED), answer, seeds, cycles, first)
    print(finish(unit, run_dir, rec_dir, agent, answer, facts, problems, not problems, set(), seeds, cycles, first))


def do_load(args):

    """
    Purpose: Rebuild a scratch run from a run kept in evidence/ai_runs/ - the
             model and the answer - with no AI call, and check it at once
             (shadow_recheck), against the contract at HEAD.
    """
    unit = args.modules
    ev = REPO / "verif_automation" / "evidence" / "ai_runs" / args.source
    if not (ev / "out").is_dir() or not (ev / "answer.json").exists():
        sys.exit(f"{ev} holds no shadow-model run (out/ and answer.json)")
    if (ev / "contract.json").exists() and json.loads((ev / "contract.json").read_text()).get("unit") != unit:
        sys.exit(f"{ev.name} is not a run for {unit}")
    _, _, run_dir, agent, _ = new_run(unit)
    shutil.copytree(ev / "out", agent / "out", dirs_exist_ok=True)
    shutil.copy2(ev / "answer.json", run_dir / "record" / "answer.json")
    print(f"loaded {ev.name} into {run_dir.name}")
    args.run = run_dir.name
    do_recheck(args)


def do_show(args):

    """Purpose: Print the run's summary, the model and the start of the last divergences report."""
    run_dir = latest(args.modules, args.run)
    for f in (run_dir / "record" / "summary.md", model_path(run_dir / "agent", args.modules)):
        if f.exists():
            print(f"----- {f.relative_to(run_dir)} -----")
            print(f.read_text())
    div = run_dir / "record" / "divergences.md"
    if div.exists():
        text = div.read_text().splitlines()
        print(f"----- record/divergences.md ({len(text)} lines; the first 80) -----")
        print("\n".join(text[:80]))


def main():

    """Purpose: The steps of the flow."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("run", "load", "recheck", "show"):
        s = sub.add_parser(name)
        s.add_argument("--modules", required=True, help="the module")
        s.add_argument("--run", help="a scratch run's name (default: the newest)")
        s.add_argument("--no-record", action="store_true")
        if name in ("run", "recheck", "load"):
            s.add_argument("--seeds", type=int, help="seeds to run (default: the profile's, else 4)")
            s.add_argument("--cycles", type=int, help="clocks per seed (default: the profile's, else 2000)")
        if name == "run":
            s.add_argument("--model")
            s.add_argument("--effort", choices=T.EFFORTS)
            s.add_argument("--dry-run", action="store_true")
        if name == "load":
            s.add_argument("--from", dest="source", required=True, help="the run's folder in evidence/ai_runs/")
    args = ap.parse_args()
    {"run": do_run, "load": do_load, "recheck": do_recheck, "show": do_show}[args.step](args)


if __name__ == "__main__":
    main()
