"""Local checks for the public exercise. Run python3 -B -m unittest -v."""
import itertools
import json
import unittest
import replay as r


class RelayTests(unittest.TestCase):
    def test_public_controls(self):
        scores = r.compare()
        self.assertEqual([x["passed"] for x in scores.values()], [4, 8, 8, 16])
        self.assertEqual([x["all_four"] for x in scores.values()], [0, 0, 0, 4])
        for x in scores.values():
            self.assertEqual((x["cases"], x["trace_checks"]), (16, 128))

    def test_complete_factorial(self):
        self.assertEqual(len(r.ITEM), 16)
        self.assertEqual(set(r.ITEM), set(r.WORLD))
        old = r.read(r.ROOT / "unchanged.json")
        ref = r.read(r.ROOT / "worked.json")
        for f in r.BRIEFS["families"]:
            self.assertEqual(len(set(f["cases"])), 4)
            cells = set()
            for cid in f["cases"]:
                self.assertEqual(old[cid], f["parent"])
                world = r.WORLD[cid]
                self.assertEqual(len(set(t["samples"] for t in f["trials"])), 8)
                cells.add((world["reply"], tuple(world["interval_mm"])))
                found = []
                for mount, rule in itertools.product(f["mounts"], f["rules"]):
                    p = dict(mount=mount, rule=rule)
                    if r.evaluate(cid, p)["passed"]:
                        found.append(p)
                self.assertEqual(found, [ref[cid]])
            self.assertEqual(len(cells), 4)

    def test_distinguishing_questions(self):
        for f in r.BRIEFS["families"]:
            a, b = f["rules"]
            witnesses = [t for t in f["trials"]
                         if r.response(a, t["samples"]) != r.response(b, t["samples"])]
            self.assertGreater(len(witnesses), 0)

    def test_boundaries(self):
        for gap in range(1, 10):
            x = ("11" + "0"*gap + "11").ljust(16, "0")
            self.assertEqual(r.response("double", x), gap <= 4)
        for n in range(17):
            x = ("1"*n).ljust(16, "0")
            self.assertEqual(r.response("tap", x), 2 <= n <= 4)
            self.assertEqual(r.response("hold", x), n >= 7)
            self.assertEqual(r.response("single", x), n >= 2)
        self.assertFalse(r.response("live", "1"*15 + "0"))
        self.assertTrue(r.response("memory", "1"*15 + "0"))
        self.assertFalse(r.response("cw", "++".ljust(16, "0")))
        self.assertTrue(r.response("ccw", "---".ljust(16, "0")))
        self.assertTrue(r.evaluate("B2", {"mount": "shallow", "rule": "memory"})["fit"])

    def test_partial_or_illegal_input(self):
        for bad in [None, {}, [], {"F7": {"mount": "wide", "rule": "double"}}]:
            with self.assertRaises(ValueError):
                r.score(bad)
        with self.assertRaises(ValueError):
            json.loads('{"F7":1,"F7":2}', object_pairs_hook=r.unique)
        for bad in [{}, {"mount": [], "rule": "double"},
                    {"mount": "wide", "rule": "tap"}, {"mount": "wide", "rule": "double", "score": 1}]:
            with self.assertRaises(ValueError):
                r.evaluate("F7", bad)
        for bad in ["0"*15, "0"*17, "+"*16]:
            with self.assertRaises(ValueError):
                r.response("single", bad)

    def test_every_handoff(self):
        for cid, family in r.ITEM.items():
            designs = [dict(mount=m, rule=rule)
                       for m, rule in itertools.product(family["mounts"], family["rules"])]
            for old, new in itertools.product(designs, repeat=2):
                record = r.relay_record(cid, old, new)
                clean = json.loads(json.dumps(record))
                self.assertEqual(r.score(clean), r.score({cid: new}, cid))
                self.assertEqual(r.score(clean, cid)["summary"]["cases"], 1)

    def test_inconsistent_handoff(self):
        record = r.relay_record("F7", r.ITEM["F7"]["parent"],
                                dict(mount="wide", rule="double"))
        self.assertEqual(record["chosen"]["hits"], 8)
        self.assertEqual(record["inherited"]["mismatches"][0]["event"], "One wave")
        with self.assertRaises(ValueError):
            r.score(record, "F2")
        for invalid in [dict(record, chosen=None), dict(record, synthetic=1),
                        dict(record, interval_mm=[1, 2]), dict(record, case="F0")]:
            with self.assertRaises(ValueError):
                r.score(invalid)
        record["inherited"]["mismatches"] = []
        with self.assertRaises(ValueError):
            r.score(record)

    def test_summary_and_first_disagreement(self):
        a = r.score({"F7": {"mount": "slim", "rule": "single"}}, "F7")
        self.assertEqual(a["summary"]["passed"], 0)
        t = a["results"][0]
        self.assertFalse(t["fit"])
        self.assertEqual(t["errors"][0]["event"], "One wave")
        self.assertEqual((t["errors"][0]["expected"], t["errors"][0]["got"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
