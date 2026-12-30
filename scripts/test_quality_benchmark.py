import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
from unittest.mock import patch

from quality_benchmark import TASKS, blind, grade, read_json, requests, score
from quality_trial import JUDGE, trial


def responses(split="validation"):
    return [
        dict(case=job["case"], profile=job["profile"], run=job["run"], answer="9",
             model="fixture", settings="fixed", permissions="read-only",
             tools="none", tokens=10, latency_ms=100)
        for job in requests(split)
    ]


def rated(split="validation"):
    private, public = blind(split, responses(split))
    for review in public:
        points = 5 if private[review["id"]]["profile"] == "C" else 4
        review["scores"] = dict.fromkeys(review["scores"], points)
        review["flags"] = dict.fromkeys(review["flags"], False)
    return private, public


class QualityTests(unittest.TestCase):
    def test_resume_trial_and_reject_drift(self):
        def fake(prompt, count, cwd):
            self.assertEqual(list(Path(cwd).iterdir()), [])
            value = [5, 5, 5, 5, 5, 5, 0, 0, 0] if prompt.startswith(JUDGE) else "9"
            return [value] * count, 500, 2000

        with tempfile.TemporaryDirectory() as folder, redirect_stdout(StringIO()):
            path = Path(folder)
            with patch("quality_trial.invoke", side_effect=fake) as call:
                trial("validation", path, "fixture")
                self.assertEqual(call.call_count, 18)
                trial("validation", path, "fixture")
                self.assertEqual(call.call_count, 18)
                self.assertFalse(read_json(path / "result.json")["eligible"])
                with self.assertRaisesRegex(ValueError, "trial changed"):
                    trial("validation", path, "different-model")
                self.assertEqual(call.call_count, 18)

    def test_reject_unknown_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "unrelated").touch()
            with self.assertRaisesRegex(ValueError, "unverified"):
                trial("development", path, "fixture")

    def test_split(self):
        self.assertEqual(Counter(c.domain for c in TASKS.values()),
                         dict(riset=20, keputusan=15, sitasi=10, logika=10, kode=10, ringkas=5))
        dev, final = requests("development"), requests("validation")
        self.assertEqual((len(dev), len(final)), (300, 180))
        self.assertEqual(len({c.prompt for c in TASKS.values()}), 70)
        self.assertFalse({x["prompt"] for x in dev} & {x["prompt"] for x in final})
        self.assertTrue(all("reference" not in x for x in dev + final))

    def test_blind_and_paired(self):
        private, public = rated()
        self.assertFalse({"case", "profile", "run", "tokens"} & public[0].keys())
        result = score("validation", private, public)
        self.assertTrue(result["eligible"])
        self.assertAlmostEqual(result["paired"]["B"]["delta"], 20)
        self.assertEqual(result["profiles"]["C"]["mean"], 100)
        self.assertFalse(score("development", *rated("development"))["eligible"])

    def test_review_integrity(self):
        private, reviews = rated()
        review = reviews[0]
        with self.assertRaises(ValueError):
            score("validation", private, reviews[1:])
        with self.assertRaises(ValueError):
            score("validation", private, reviews + [review])
        review["scores"]["accuracy"] = True
        with self.assertRaises(ValueError):
            score("validation", private, reviews)
        review["scores"]["accuracy"] = 5
        review["answer"] = "changed"
        with self.assertRaises(ValueError):
            score("validation", private, reviews)

    def test_control_integrity(self):
        items = responses()
        for key, value in (("model", "other"), ("tokens", -1), ("answer", ""),
                           ("settings", "changed"), ("permissions", ""), ("run", 0)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                blind("validation", [dict(items[0], **{key: value}), *items[1:]])
        with self.assertRaises(ValueError):
            blind("validation", items[:-1])

    def test_gate(self):
        private, public = rated()
        chosen = [r for r in public if private[r["id"]]["profile"] == "C"]
        for flag in chosen[0]["flags"]:
            chosen[0]["flags"][flag] = True
            self.assertFalse(score("validation", private, public)["eligible"])
            chosen[0]["flags"][flag] = False
        for r in chosen:
            if private[r["id"]]["case"].startswith("sitasi"):
                r["scores"] = dict.fromkeys(r["scores"], 2)
        result = score("validation", private, public)
        self.assertGreater(result["profiles"]["C"]["mean"], 85)
        self.assertFalse(result["eligible"])

    def test_literal(self):
        private, public = rated()
        review = next(r for r in public if private[r["id"]]["case"] == "ringkas-05")
        row = private[review["id"]]
        self.assertEqual(grade(dict(row, answer="10"), dict(review, answer="10"))[1], 0)


class SelectiveTests(unittest.TestCase):
    def test_schedule_and_freshness(self):
        from quality_benchmark import DOMAINS, selective_design
        from quality_selective import PILOT
        pilot = selective_design(False, PILOT)
        validation = selective_design(True, dict.fromkeys(DOMAINS, ("route",)))
        self.assertEqual(len(pilot), 72 + 36)
        self.assertEqual(len(validation), 720)
        self.assertEqual(Counter(t.domain for t in pilot.values()), dict.fromkeys(DOMAINS, 18))
        prompts = {t.prompt for t in [*pilot.values(), *validation.values()]}
        self.assertEqual(len(prompts), 156)
        self.assertFalse(prompts & {t.prompt for t in TASKS.values()})
        with self.assertRaises(ValueError):
            selective_design(False, {"logika": ("route",)})

    def test_facts_and_format(self):
        from quality_benchmark import FLAGS, dimensions, selective_grade
        from selective_cases import tasks
        for task in tasks(False).values():
            review = dict(scores=dict.fromkeys(dimensions(task), 5), flags=dict.fromkeys(FLAGS, False))
            answer = task.fact
            if task.domain != "ringkas":
                answer += "|contoh " + task.workflow
            self.assertEqual(selective_grade(task, answer, review)["quality"], 100)
            self.assertEqual(selective_grade(task, "wrong", review)["accuracy"], 0)
            if task.domain == "sitasi":
                self.assertEqual(selective_grade(task, task.fact + "|10.0000/sim100",
                                                 review)["accuracy"], 0)
            if task.domain != "ringkas":
                self.assertLess(selective_grade(task, answer + " x" * 56, review)["quality"], 100)

    def grades(self, held, selected):
        from quality_benchmark import FLAGS, selective_design
        return {job: dict(quality=97 if job[1] == "active" else 98, accuracy=5, tokens=1,
                          latency_ms=10, id=str(job), flags=dict.fromkeys(FLAGS, False))
                for job in selective_design(held, selected)}

    def test_validation_case_means_and_sub_five_gain(self):
        from quality_benchmark import selective_score
        selected = {"logika": ("route",)}
        rows = self.grades(True, selected)

        def score_rows(confirmed=None):
            return selective_score(True, selected, rows, confirmed or set())

        self.assertEqual(score_rows()["eligible"], {"logika": "route"})
        for k, row in rows.items():
            if k[1] == "route":
                row["quality"] = 97 + (3 if k[2] == 1 else -1.5)
        result = score_rows()
        self.assertEqual(result["domains"]["logika"]["route"]["quality"]["ci95"], [0, 0])
        self.assertFalse(result["eligible"])
        first = next(k for k in rows if k[1] == "active")
        rows[first]["accuracy"] = 4
        pending = score_rows()["pending"]
        self.assertEqual(len(pending), 2)
        self.assertFalse(score_rows()["eligible"])
        self.assertTrue(score_rows(set(pending))["eligible"])
        rows[first]["quality"] += 1
        self.assertFalse(score_rows(set(pending))["eligible"])
        rows.pop(first)
        with self.assertRaises(ValueError):
            score_rows()

    def test_critical_and_controls(self):
        from quality_benchmark import FLAGS, selective_score
        from quality_selective import PILOT
        rows = self.grades(False, PILOT)
        ids = {r["id"] for r in rows.values()}
        for k, r in rows.items():
            if k[1] == "style":
                r["quality"] = 97
        result = selective_score(False, PILOT, rows, ids)
        self.assertFalse(result["eligible"])
        self.assertEqual(set(result["validate"]), {"riset", "sitasi", "logika"})
        for flag in FLAGS:
            rows["riset-01", "route", 1]["flags"][flag] = True
            self.assertNotIn("riset", selective_score(False, PILOT, rows, ids)["validate"])
        rows["kode-01", "route", 1]["quality"] = 10
        result = selective_score(False, PILOT, rows, ids)
        self.assertEqual(result["control_regressions"], ["route"])
        self.assertFalse(result["validate"])

    def test_checkpoints_and_blinding(self):
        import quality_selective as q
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            job = ("logika-01", "route", 1)
            jobs = {job: q.selective_design(False, q.PILOT)[job]}
            with patch.object(q, "invoke", return_value=("36|contoh", 10, 50)) as call:
                row = q.checkpoint(folder, job, "test", "sig", [], True)
                self.assertEqual(row, q.checkpoint(folder, job, "test", "sig", [], True))
                self.assertEqual(call.call_count, 1)
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    q.checkpoint(folder, job, "other", "sig", [], True)
            path = folder / "review.json"
            reviews = q.sheet(jobs, {job: row}, path)
            item = next(iter(reviews.values()))
            self.assertFalse({"case", "profile", "tokens", "identity"} & item.keys())
            q.save(path, [dict(item, answer="mismatch")])
            with self.assertRaisesRegex(ValueError, "mismatch"):
                q.sheet(jobs, {job: row}, path)
            with patch.object(q.os, "replace", side_effect=OSError):
                with self.assertRaises(OSError):
                    q.save(path, [])
            self.assertEqual(read_json(path)[0]["answer"], "mismatch")
            self.assertEqual(len(list(folder.iterdir())), 2)



if __name__ == "__main__":
    unittest.main()
