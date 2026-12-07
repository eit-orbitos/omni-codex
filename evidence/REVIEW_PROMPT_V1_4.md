Perform an independent AI-assisted software and methodological review of Omni-CodeX V1.4 by Toni Mladenovski, NOVA Q / EIT. Review the supplied source, tests, and README only; the referenced baseline archive and paper are NOT provided. You have not been shown another review. Return PASS / REVISE / BLOCK for this candidate scope, severity-ranked findings, exact functions, minimal reproducible counterexamples, expected versus actual outcomes, proposed fixes, and tests that should be added. Examine input validation, nonfinite values, identifiers, missing and mismatched participants, per-participant/category weighting, composite-score interpretation, formula matching, and review-receipt authenticity. Distinguish reasoned counterexamples from actually executed tests; do not claim code execution unless you did it. Assess construct validity and limits of the three human-response experiments. NOT_PROOF must remain. An AI-assisted review is not human peer review or scientific validation. Do not publish or modify files. Give your own independent review, not generic encouragement.

FILE: src/omni_codex_v1_4.py
SHA256: c18227b7283d7c2fe096726182d9a5b3e58dc588a8e12db9c16323bdb9a0127d
```
"""Omni-CodeX V1.4 candidate. Author: Mr. Toni Mladenovski.
Descriptive research only. NOT_PROOF. No external control.
"""
import math, json, hashlib, re, unicodedata
from collections import defaultdict
from statistics import mean
from pathlib import Path

CATEGORIES = {
    "EXP_01": ("scientific_formula", "random_sequence", "artistic_symbolic"),
    "EXP_02": ("scientific_text", "spiritual_philosophical_text", "linguistic_symbolic_text"),
    "EXP_03": ("scientific_form", "spiritual_form", "symbolic_linguistic_form"),
}
PRIMARY = {"EXP_01": "score_1", "EXP_02": "score_2", "EXP_03": "score_3"}
STATUS = {"proof_status": "NOT_PROOF", "no_overclaim": "ACTIVE", "article_6": "SUPREME", "safe_software_only": True, "real_world_control": False}

def rating(x):
    if isinstance(x, bool): raise ValueError("Boolean rating")
    x = float(x)
    if not math.isfinite(x) or not 1 <= x <= 5: raise ValueError("Invalid rating")
    return x

def analyze(rows, *, data_kind):
    if data_kind not in {"SYNTHETIC_DEMO", "HUMAN_REPORTED_UNVERIFIED"}: raise ValueError("Explicit provenance required")
    groups = defaultdict(list); seen = set()
    for row in rows:
        exp, cat = row["experiment_id"], row["stimulus_category"]
        if exp not in CATEGORIES or cat not in CATEGORIES[exp]: raise ValueError("Unknown experiment/category")
        pid, sid = row["participant_id"], row["stimulus_id"]
        if not isinstance(pid,str) or not pid.strip() or not isinstance(sid,str) or not sid.strip(): raise ValueError("Missing identifier")
        key=(pid,exp,sid)
        if key in seen: raise ValueError("Duplicate observation")
        seen.add(key)
        for i in range(1,5 if exp=="EXP_01" else 6): rating(row[f"score_{i}"])
        groups[exp,cat,pid].append(rating(row[PRIMARY[exp]]))
    results={}
    for exp,cats in CATEGORIES.items():
        values={}
        for cat in cats:
            participants=[mean(v) for (e,c,p),v in groups.items() if (e,c)==(exp,cat)]
            values[cat]={"mean":mean(participants) if participants else None,"n":len(participants)}
        results[exp]=values
    # Descriptive balanced-cell index. No inferential or validation claim.
    indices={e:mean([c["mean"] for c in cats.values()]) if all(c["n"] for c in cats.values()) else None for e,cats in results.items()}
    complete=all(v is not None for v in indices.values())
    return {**STATUS,"data_kind":data_kind,"observations":len(seen),"categories":results,"indices":indices,"combined_status":"DESCRIPTIVE_ONLY" if complete else "INCOMPLETE_NO_COMBINED_SCORE","combined_sum":sum(indices.values()) if complete else None,"combined_mean":mean(indices.values()) if complete else None,"formula":"O_test = R + Mn + Tr; normalized mean = O_test / 3","scientific_validation":False}

def formula_overlap(sr,en, pairs):
    """Literal normalized formula checks, never semantic equivalence."""
    if not sr.strip() or not en.strip() or not pairs: raise ValueError("Missing text or registry")
    norm=lambda t:re.sub(r"\s+","",unicodedata.normalize("NFC",t))
    a,b=norm(sr),norm(en)
    checks=[{"sr":s,"en":e,"present_in_both":norm(s) in a and norm(e) in b} for s,e in pairs]
    return {**STATUS,"metric":"LITERAL_FORMULA_PRESENCE_ONLY","semantic_equivalence":"NOT_EVALUATED","checks":checks}

def review_receipt(provider, source_sha256, response_path):
    """Record a supplied review, not proof of provider identity or independent execution."""
    if provider not in {"Kimi","Gemini","ChatGPT"}: raise ValueError("Unknown reviewer")
    if not re.fullmatch(r"[a-f0-9]{64}",source_sha256): raise ValueError("Invalid source hash")
    p=Path(response_path); data=p.read_bytes()
    if not data.strip(): raise ValueError("Empty response")
    return {"provider_label":provider,"source_sha256":source_sha256,"response_sha256":hashlib.sha256(data).hexdigest(),"status":"RESPONSE_SUPPLIED_UNVERIFIED","proof_status":"NOT_PROOF"}

```

FILE: tests/test_v14.py
SHA256: 36f9287a70aac42083a87fc869f47c13b0b1321b732972b32ea36ee4e4f32049
```
import unittest, math, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from omni_codex_v1_4 import *

class Tests(unittest.TestCase):
    def rows(self):
        return [dict(participant_id="SYN001",stimulus_id=c,experiment_id=e,stimulus_category=c,**{f"score_{i}":3 for i in range(1,6)}) for e,cats in CATEGORIES.items() for c in cats]
    def test_invalid(self):
        for v in [float("nan"),float("inf"),0,6,True]:
            with self.assertRaises(ValueError): rating(v)
    def test_complete(self):
        r=analyze(self.rows(),data_kind="SYNTHETIC_DEMO"); self.assertEqual(r["combined_sum"],9); self.assertEqual(r["combined_mean"],3)
    def test_missing(self):
        self.assertIsNone(analyze(self.rows()[:-1],data_kind="SYNTHETIC_DEMO")["combined_mean"])
    def test_empty(self):
        self.assertIsNone(analyze([],data_kind="SYNTHETIC_DEMO")["combined_sum"])
    def test_duplicate(self):
        r=self.rows(); r.append(r[0]);
        with self.assertRaises(ValueError): analyze(r,data_kind="SYNTHETIC_DEMO")
    def test_unknown_category(self):
        r=self.rows(); r[0]["stimulus_category"]="bad"
        with self.assertRaises(ValueError): analyze(r,data_kind="SYNTHETIC_DEMO")
    def test_provenance(self):
        with self.assertRaises(ValueError): analyze(self.rows(),data_kind="UNKNOWN")
    def test_four_items(self):
        r=self.rows(); del r[0]["score_5"]; self.assertEqual(analyze(r,data_kind="SYNTHETIC_DEMO")["combined_mean"],3)
    def test_formula(self):
        r=formula_overlap("O=S×D×J", "O = S × D × L", [("O=S×D×J","O=S×D×L")]); self.assertTrue(r["checks"][0]["present_in_both"]); self.assertEqual(r["semantic_equivalence"],"NOT_EVALUATED")
if __name__=="__main__": unittest.main()

```

FILE: README.md
SHA256: f9ad33d1484547fc6202d89050c487a91abb62cc6772fa815ee3ee1d007beb24
```
# Omni-CodeX V1.4 — private review candidate
Author: Mr. Toni Mladenovski | NOVA Q / EIT
NOT_PROOF / NO_OVERCLAIM / SAFE_SOFTWARE_ONLY / ARTICLE_6_SUPREME

This is a standalone hardened analysis layer, not an in-place replacement or a validated human research instrument. The original V1.3 archive is preserved byte-for-byte under baseline/. Its historical demo outputs are synthetic, not participant evidence; do not publish those images or scores as observed human data. The original bilingual DOCX is included unmodified for review; its academic claims and bibliography require editorial checks. The candidate uses primary item per experiment and participant-weighted means within condition, then equally weighted condition means. This is a proposed descriptive scoring convention requiring author and methodological approval, not a psychometrically validated scale. A combined score is suppressed if any category lacks observations. Presence of all conditions does not establish a complete matched participant design. Formula matching is literal only. Kimi/Gemini review receipts pending. Do not publish until review, rights/license and patent screening are resolved. No real human data included. AI-generated example photos are illustrations, not evidence.

Run: `python -m unittest discover -s tests -v`
Verify: `python verify.py`

```