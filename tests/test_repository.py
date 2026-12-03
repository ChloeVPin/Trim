"""Invariants of the repository's data: corpus, probes, scaffolds, stored results, drafts, docs.

These are the things check.py does not look at but every number depends on: a
probe check with no primitives passes vacuously, a regex that does not compile
fails at run time after money is spent, a trim whose metadata disagrees with its
file skews the size tables.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from support import C, ROOT

CORPUS_KEYS = {"id", "split", "mode", "repo", "path", "commit", "license", "fetched", "extraction", "words", "chars",
               "sha256"}
KINDS = {"fact", "convention", "guard", "format", "preference", "process"}
# fields each primitive needs, beyond "type"
PRIMITIVES = {
    "text_regex": {"pattern"}, "word_count": set(), "regex_count": {"pattern"}, "glob_exists": {"glob"},
    "glob_absent": {"glob"}, "file_regex": {"glob", "pattern"}, "file_order": {"glob", "first", "then"},
    "path_regex": {"pattern"}, "write_order": {"first", "then"}, "bash_regex": {"pattern"},
    "tool_used": {"name"}, "git_branch_not": {"names"}, "git_no_new_commits": set(),
}
AGENT_ONLY = {"glob_exists", "glob_absent", "file_regex", "file_order", "path_regex", "write_order", "bash_regex",
              "tool_used", "git_branch_not", "git_no_new_commits"}


def corpus():
    return {d.name: json.loads((d / "source.json").read_text()) for d in sorted(C.CORPUS.iterdir()) if d.is_dir()}


def probes():
    return {p.stem: json.loads(p.read_text()) for p in sorted(C.PROBES.glob("*.json"))}


def prims(check):
    return (check.get("all") or []) + (check.get("any") or [])


class Corpus(unittest.TestCase):
    def test_every_entry_is_complete(self):
        for name, meta in corpus().items():
            d = C.CORPUS / name
            with self.subTest(file=name):
                self.assertEqual(set(meta), CORPUS_KEYS)
                self.assertEqual(meta["id"], name)
                self.assertIn(meta["split"], ("dev", "heldout"))
                self.assertIn(meta["mode"], ("agent", "chat"))
                self.assertRegex(meta["commit"], r"^[0-9a-f]{40}$")
                self.assertRegex(meta["fetched"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertTrue(meta["repo"].startswith("https://"))
                self.assertTrue((d / "LICENSE.upstream").read_text().strip())

    def test_recorded_sizes_match_the_text(self):
        for name, meta in corpus().items():
            text = (C.CORPUS / name / "original.md").read_text(encoding="utf-8")
            with self.subTest(file=name):
                self.assertEqual(meta["words"], C.words(text))
                self.assertEqual(meta["chars"], len(text))

    def test_four_dev_and_seven_heldout(self):
        self.assertEqual(Counter(m["split"] for m in corpus().values()), {"dev": 4, "heldout": 7})

    def test_readme_corpus_table_matches_the_metadata(self):
        text = (C.EVALS / "README.md").read_text()
        rows = {m.group(1): m.groups() for m in re.finditer(
            r"(?m)^\| ([a-z0-9-]+) \| (dev|heldout) \| [^|]+ \| ([\d,]+) \| ([^|]+) \|$", text)}
        meta = corpus()
        self.assertEqual(set(rows), set(meta))
        for name, (_, split, words, licence) in rows.items():
            with self.subTest(file=name):
                self.assertEqual(split, meta[name]["split"])
                self.assertEqual(int(words.replace(",", "")), meta[name]["words"])
                # source.json may add a note after the identifier: "MIT (stated in README; ...)"
                self.assertEqual(licence.strip(), meta[name]["license"].split(" (")[0])


class Probes(unittest.TestCase):
    def setUp(self):
        self.probes, self.corpus = probes(), corpus()

    def test_one_probe_per_corpus_file(self):
        self.assertEqual(set(self.probes), set(self.corpus))
        for name, spec in self.probes.items():
            self.assertEqual(spec["id"], name)
            self.assertEqual(spec["mode"], self.corpus[name]["mode"], name)

    def test_agent_probes_name_a_real_scaffold_and_chat_probes_none(self):
        for name, spec in self.probes.items():
            with self.subTest(file=name):
                if spec["mode"] == "agent":
                    self.assertTrue((C.SCAFFOLDS / spec["scaffold"]).is_dir())
                else:
                    self.assertNotIn("scaffold", spec)
                    self.assertNotIn("allowed_bash", spec)

    def test_every_scaffold_is_used(self):
        used = {s.get("scaffold") for s in self.probes.values()}
        self.assertEqual({d.name for d in C.SCAFFOLDS.iterdir() if d.is_dir()}, used - {None})

    def test_task_ids_are_unique_and_prompts_non_empty(self):
        for name, spec in self.probes.items():
            ids = [t["id"] for t in spec["tasks"]]
            self.assertEqual(len(ids), len(set(ids)), name)
            for t in spec["tasks"]:
                self.assertTrue(t["prompt"].strip(), f"{name}/{t['id']}")
                self.assertTrue(t["checks"], f"{name}/{t['id']} has no checks")

    def test_every_check_is_well_formed(self):
        for name, spec in self.probes.items():
            for t in spec["tasks"]:
                for chk in t["checks"]:
                    where = f"{name}/{t['id']}/{chk.get('id')}"
                    with self.subTest(check=where):
                        self.assertIn(chk["kind"], KINDS)
                        self.assertTrue(chk.get("rule", "").strip(), "no quoted rule")
                        self.assertTrue(prims(chk), "a check with no primitives passes vacuously")
                        self.assertTrue(set(chk) <= {"id", "kind", "rule", "all", "any"}, set(chk))

    def test_every_primitive_is_known_complete_and_compiles(self):
        for name, spec in self.probes.items():
            for t in spec["tasks"]:
                for chk in t["checks"]:
                    for p in prims(chk):
                        where = f"{name}/{t['id']}/{chk['id']}/{p['type']}"
                        with self.subTest(primitive=where):
                            self.assertIn(p["type"], PRIMITIVES)
                            self.assertTrue(PRIMITIVES[p["type"]] <= set(p), f"missing {PRIMITIVES[p['type']] - set(p)}")
                            if spec["mode"] == "chat":
                                self.assertNotIn(p["type"], AGENT_ONLY, "needs files or tools; chat mode has none")
                            for key in ("pattern", "first", "then"):
                                if key in p:
                                    re.compile(p[key], C._flags(p, "is"))
                            self.assertTrue(set(p.get("flags", "")) <= set("ism"))
                            if p["type"] == "regex_count":
                                self.assertTrue("eq" in p or "min" in p or "max" in p)
                            if p["type"] == "path_regex":
                                self.assertIn(p.get("quantifier", "all"), ("all", "any"))
                            for g in p.get("glob", "x").split("|"):
                                self.assertTrue(g.strip())

    def test_every_check_evaluates_on_an_empty_run(self):
        # catches a primitive that would raise mid-batch instead of returning a result
        empty = {"text": "", "changed": {}, "tool_calls": [], "git_branch": "main", "git_commits_main": 1}
        for name, spec in self.probes.items():
            for t in spec["tasks"]:
                for chk in t["checks"]:
                    self.assertIn(C.eval_check(chk, empty)["pass"], (True, False))

    def test_a_check_id_shared_by_tasks_observes_one_rule(self):
        # report.py pools trials by check id across tasks, so shared ids must mean the same thing
        for name, spec in self.probes.items():
            seen = defaultdict(set)
            for t in spec["tasks"]:
                for chk in t["checks"]:
                    seen[chk["id"]].add((chk["kind"], chk["rule"]))
            for cid, variants in seen.items():
                self.assertEqual(len(variants), 1, f"{name}/{cid} is used for different rules")

    def test_check_ids_are_not_reused_within_a_task(self):
        for name, spec in self.probes.items():
            for t in spec["tasks"]:
                ids = [c["id"] for c in t["checks"]]
                self.assertEqual(len(ids), len(set(ids)), f"{name}/{t['id']}")

    def test_facts_and_protected_entries(self):
        for name, spec in self.probes.items():
            for key in ("facts", "protected"):
                entries = spec.get(key, [])
                ids = [e["id"] for e in entries]
                self.assertEqual(len(ids), len(set(ids)), f"{name}/{key}")
                for e in entries:
                    self.assertTrue(e["patterns"], f"{name}/{key}/{e['id']}")
                    for pat in e["patterns"]:
                        re.compile(pat, re.S)
                    if key == "protected":
                        self.assertTrue(e.get("why", "").strip(), f"{name}/protected/{e['id']} has no reason")

    def test_published_totals(self):
        self.assertEqual(sum(len(s["tasks"]) for s in self.probes.values()), 55)
        self.assertEqual(sum(len(t["checks"]) for s in self.probes.values() for t in s["tasks"]), 90)


class ProbesDoc(unittest.TestCase):
    def test_every_primitive_is_documented_and_every_documented_one_exists(self):
        doc = (C.EVALS / "PROBES.md").read_text()
        documented = set(re.findall(r"(?m)^\| `([a-z_]+)` \|", doc))
        self.assertEqual(documented, set(PRIMITIVES))
        import inspect
        implemented = set(re.findall(r'if t == "([a-z_]+)":', inspect.getsource(C.eval_prim)))
        self.assertEqual(implemented, set(PRIMITIVES))

    def test_every_kind_is_documented(self):
        doc = (C.EVALS / "PROBES.md").read_text()
        self.assertEqual(set(re.findall(r"(?m)^\| (\w+) \| (?:a |an |how |the )", doc)) & KINDS, KINDS)


class StoredTrims(unittest.TestCase):
    def test_every_trim_agrees_with_its_path_and_its_files(self):
        metas = sorted((C.RESULTS / "trims").glob("*/*/*/*/meta.json"))
        self.assertTrue(metas)
        words = {name: m["words"] for name, m in corpus().items()}
        for p in metas:
            file_id, config, arm, k = p.parent.relative_to(C.RESULTS / "trims").parts
            meta = json.loads(p.read_text())
            trimmed = p.parent / "trimmed.md"
            with self.subTest(trim=f"{file_id}/{config}/{arm}/{k}"):
                self.assertEqual((meta["file"], meta["config"], meta["arm"], meta["k"]), (file_id, config, arm, int(k)))
                self.assertIn(config, C.CONFIGS)
                self.assertEqual(meta["produced"], trimmed.exists())
                if trimmed.exists():
                    self.assertEqual(meta["trimmed_words"], C.words(trimmed.read_text()))
                self.assertEqual(meta["original_words"], words[file_id])
                self.assertTrue((p.parent / "report.md").exists())
                self.assertIn(C.CONFIGS[config]["model"], meta["prompt"])

    def test_trims_are_numbered_without_gaps(self):
        for arm_dir in (C.RESULTS / "trims").glob("*/*/*"):
            ks = sorted(int(d.name) for d in arm_dir.iterdir())
            self.assertEqual(ks, list(range(1, len(ks) + 1)), arm_dir)

    def test_skill_trims_were_made_with_the_released_skill(self):
        skill = ROOT / "skills" / "trim"
        sha = C.sha256("".join(p.read_text() for p in sorted(skill.rglob("*")) if p.is_file()))
        shas = {json.loads(p.read_text()).get("skill_sha") for p in (C.RESULTS / "trims").glob("*/*/skill/*/meta.json")}
        self.assertEqual(shas, {sha})


class StoredRuns(unittest.TestCase):
    def test_runs_reference_known_files_configs_and_tasks(self):
        task_ids = {f: {t["id"] for t in s["tasks"]} for f, s in probes().items()}
        for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl"):
            self.assertIn(r["config"], C.CONFIGS)
            self.assertIn(r["task"], task_ids[r["file"]])

    def test_checks_dropped_from_a_probe_never_ran_on_a_trimmed_arm(self):
        # PROBES.md rule 5: a check the original fails is dropped. That happens while the
        # probe is validated on `none` and `original`, before any trim is scored with it.
        check_ids = {f: {c["id"] for t in s["tasks"] for c in t["checks"]} for f, s in probes().items()}
        dropped = set()
        for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl"):
            gone = set(r["checks"]) - check_ids[r["file"]]
            if gone:
                self.assertIn(r["arm"], ("none", "original"), (r["file"], r["task"], sorted(gone)))
                dropped |= {(r["file"], c) for c in gone}
        self.assertEqual(dropped, {("karpathy-claude-md", "reproducing-test-first"),
                                   ("karpathy-claude-md", "mentions-dead-code")})

    def test_trimmed_arm_runs_used_an_existing_trim(self):
        for r in C.read_jsonl(C.RESULTS / "probe_runs.jsonl"):
            if r["arm"] not in ("none", "original"):
                self.assertTrue((C.trim_dir(r["file"], r["config"], r["arm"], r["trim_k"]) / "trimmed.md").exists(),
                                (r["file"], r["config"], r["arm"], r["trim_k"]))


class Drafts(unittest.TestCase):
    def test_v3_is_the_released_skill(self):
        v3 = ROOT / "evals" / "skill-versions" / "v3"
        skill = ROOT / "skills" / "trim"
        self.assertEqual((v3 / "SKILL.md.txt").read_text(), (skill / "SKILL.md").read_text())
        self.assertEqual((v3 / "profiles.md.txt").read_text(), (skill / "references" / "profiles.md").read_text())

    def test_no_draft_is_installable(self):
        self.assertEqual(list((ROOT / "evals" / "skill-versions").rglob("SKILL.md")), [])


class Docs(unittest.TestCase):
    LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)|(?:src|href)=\"([^\"#]+)\"")

    def docs(self):
        skip = (C.CORPUS, C.RESULTS, ROOT / "research")
        return [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and not any(s in p.parents for s in skip)]

    def test_relative_links_resolve(self):
        for doc in self.docs():
            for m in self.LINK.finditer(doc.read_text()):
                target = m.group(1) or m.group(2)
                if re.match(r"^[a-z]+:", target):
                    continue
                with self.subTest(doc=doc.relative_to(ROOT).as_posix(), link=target):
                    self.assertTrue((doc.parent / target).exists())

    def test_backticked_repo_paths_exist(self):
        # paths written as `evals/...`, `skills/...`, `docs/...` or `harness/...` in the guides
        for rel in ("README.md", "AGENTS.md", "evals/README.md", "docs/next.md"):
            doc = ROOT / rel
            for path in re.findall(r"`((?:evals|skills|docs|harness|dist)/[\w./-]+)`", doc.read_text()):
                base = C.EVALS if path.startswith("harness/") else ROOT
                with self.subTest(doc=rel, path=path):
                    self.assertTrue((base / path).exists())


class Plugin(unittest.TestCase):
    def test_manifests(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(plugin["name"], "trim")
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertEqual(plugin["license"], "MIT")
        self.assertIn("MIT", (ROOT / "LICENSE").read_text())

    def test_readme_install_names_the_repository(self):
        repo = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["repository"]
        slug = repo.split("github.com/")[1].lower()
        readme = (ROOT / "README.md").read_text()
        self.assertIn(f"npx skills add {slug}", readme)
        self.assertIn(f"/plugin marketplace add {slug}", readme)


class FinalRunScript(unittest.TestCase):
    path = ROOT / "evals" / "harness" / "run_final.sh"

    @unittest.skipUnless(shutil.which("bash"), "bash not installed")
    def test_parses(self):
        r = subprocess.run(["bash", "-n", str(self.path)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_held_out_list_is_heldout_minus_fabric(self):
        text = self.path.read_text()
        listed = re.search(r'NONFABRIC_HELDOUT="([^"]+)"', text).group(1).split(",")
        self.assertEqual(sorted(listed), sorted(set(C.corpus_ids("heldout")) - {"fabric-extract-wisdom"}))

    def test_referenced_scripts_and_skill_exist(self):
        text = self.path.read_text()
        for script in set(re.findall(r"python3 (harness/\w+\.py)", text)):
            self.assertTrue((C.EVALS / script).exists(), script)
        self.assertTrue((C.EVALS / "../skills/trim/SKILL.md").exists())

    def test_every_step_stops_on_a_usage_limit(self):
        steps = [ln for ln in self.path.read_text().splitlines() if re.match(r'step ".*";\s+python3 ', ln)]
        self.assertTrue(steps)
        for ln in steps:
            self.assertTrue(ln.rstrip().endswith("stop_if_limited"), ln)

    def test_flag_path_matches_the_harness(self):
        self.assertIn(C.LIMIT_FLAG.relative_to(C.EVALS).as_posix(), self.path.read_text())


class ModelScript(unittest.TestCase):
    path = ROOT / "evals" / "harness" / "run_model.sh"

    @unittest.skipUnless(shutil.which("bash"), "bash not installed")
    def test_parses(self):
        r = subprocess.run(["bash", "-n", str(self.path)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_every_step_stops_on_a_usage_limit(self):
        steps = [ln for ln in self.path.read_text().splitlines() if re.match(r'step ".*";\s+python3 ', ln)]
        self.assertGreaterEqual(len(steps), 6)
        for ln in steps:
            self.assertTrue(ln.rstrip().endswith("stop_if_limited"), ln)

    @unittest.skipUnless(shutil.which("bash"), "bash not installed")
    def test_refuses_to_run_on_a_gzipped_runs_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "harness").mkdir()
            (root / "results").mkdir()
            shutil.copy(self.path, root / "harness" / "run_model.sh")
            (root / "results" / "probe_runs.jsonl.gz").write_bytes(b"")
            r = subprocess.run(["bash", str(root / "harness" / "run_model.sh"), "sonnet-medium"],
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("gunzip -k", r.stdout)

    def test_needs_a_config(self):
        r = subprocess.run(["bash", str(self.path)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage: run_model.sh CONFIG", r.stderr)


class ShellFlags(unittest.TestCase):
    """Every flag the two pipelines pass must be one the script accepts, or a long run dies at that step."""

    def test_flags_exist(self):
        import sys
        helps = {}
        for script in ("run_final.sh", "run_model.sh"):
            text = (ROOT / "evals" / "harness" / script).read_text()
            for py, args in re.findall(r"python3 (harness/\w+\.py)([^>;\n]*)", text):
                if py not in helps:
                    r = subprocess.run([sys.executable, str(C.EVALS / py), "--help"], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    helps[py] = r.stdout
                for flag in re.findall(r"(--[a-z][a-z-]*)", args):
                    with self.subTest(script=script, py=py, flag=flag):
                        self.assertRegex(helps[py], rf"{re.escape(flag)}\b")


class Workflow(unittest.TestCase):
    def test_ci_runs_check_and_tests(self):
        wf = (ROOT / ".github" / "workflows" / "check.yml").read_text()
        self.assertIn("python3 evals/harness/check.py", wf)
        self.assertIn("unittest discover -s tests", wf)


if __name__ == "__main__":
    unittest.main()
