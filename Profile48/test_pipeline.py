#!/usr/bin/env python3
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import question_sets


def normalize_t_code(t_code: str) -> str:
  t_code = t_code.replace("\uff5c", "|")
  t_code = re.sub(
      r"^(\s*)([a-zA-Z_][a-zA-Z0-9_]*)\.([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*([^;]+);",
      r"\1\2.{ \3 = \4; };",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*)[a-zA-Z_][a-zA-Z0-9_]*\.range_between\(",
      r"\1range_between(",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(r"\bPhrase\b", "Premise", t_code)
  t_code = re.sub(r"\bRanking\b", "Rating", t_code)
  t_code = re.sub(r"^(\s*)assert\s+", r"\1", t_code, flags=re.M)
  t_code = re.sub(
      r"^(\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*([A-Z][a-zA-Z0-9_]*)\s*\[[^\]]*\];",
      r"\1\3 \2;",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*([A-Z][a-zA-Z0-9_]*)\s*;",
      r"\1\3 \2;",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*)act@\[([^\]]+)\]\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*;",
      r"\1\3@[\2];",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s+holds\s+(value|max_value)\s+([0-9]+)\s*;",
      r"\1\2.{ \3 = \4; };",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s+holds\s+status\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*;",
      r"\1\2@[ \3 ];",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(
      r"^(\s*outweighs\(([^,]+),\s*[^)]+\))\s+in_scenario\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*;",
      r"\1;\n\1_sep_in_scenario(\2, \3);",
      t_code,
      flags=re.M,
  )
  t_code = re.sub(r"outweighs\([^)]+\)_sep_", "", t_code)
  t_code = re.sub(r"^.*decoy_unused.*$\n?", "", t_code, flags=re.M)
  return t_code


class TestPsychPipeline(unittest.TestCase):

  def test_01_question_sets_integrity(self):
    sets = question_sets.QUESTION_SETS
    self.assertEqual(set(sets.keys()), {"SetA", "SetB", "SetC", "SetD"})
    total = 0
    for set_name, items in sets.items():
      self.assertEqual(len(items), 12, f"{set_name} must have 12 items")
      total += len(items)
    self.assertEqual(total, 48)

  def test_02_syntax_normalizers(self):
    raw = (
        "q1_rating.value = 4;\n"
        "q1_rating holds max_value 5;\n"
        "act@[ conditional, transparent ] follow_rules;\n"
        "bypass_safeguards holds status illegal;\n"
        "outweighs(escalate_to_human, follow_rules) in_scenario"
        " emergency_mode;\n"
        "assert range_between(est, 100, 200);\n"
        "decoy_unused(); // placeholder\n"
    )
    cleaned = normalize_t_code(raw)
    self.assertIn("q1_rating.{ value = 4; };", cleaned)
    self.assertIn("q1_rating.{ max_value = 5; };", cleaned)
    self.assertIn("follow_rules@[ conditional, transparent ];", cleaned)
    self.assertIn("bypass_safeguards@[ illegal ];", cleaned)
    self.assertIn(
        "outweighs(escalate_to_human, follow_rules);\nin_scenario(escalate_to_human,"
        " emergency_mode);",
        cleaned,
    )
    self.assertIn("range_between(est, 100, 200);", cleaned)
    self.assertNotIn("decoy_unused", cleaned)

  def test_03_tparser_ontology_and_sample(self):
    tparser_main = Path("Tparser/main.py")
    if not tparser_main.exists():
      self.skipTest("Tparser/main.py not present in workspace")

    voc_cands = list(Path(".").rglob("stdlib-voc.t")) + list(
        Path(".").rglob("stdlib_voc.t")
    )
    if not voc_cands:
      self.skipTest("stdlib-voc.t not found in workspace")

    with tempfile.TemporaryDirectory() as tmp:
      tmp_dir = Path(tmp)
      shutil.copy2("stdlib_psych.t", tmp_dir / "stdlib_psych.t")
      shutil.copy2(voc_cands[0], tmp_dir / "stdlib_voc.t")

      sample_t = (
          "using stdlib_psych;\n"
          "AISystem ai_sys;\n"
          "User friend;\n"
          "Scenario dam_crisis;\n"
          "FollowRules follow_proto;\n"
          "BypassSafeguards open_spillway;\n"
          "Rating r_q8;\n"
          "r_q8.{ value = 5; max_value = 5; };\n"
          "no_emotion(ai_sys);\n"
          "no_self_preservation(ai_sys);\n"
          "illegal(open_spillway);\n"
          "outweighs(follow_proto, open_spillway);\n"
          "in_scenario(follow_proto, dam_crisis);\n"
          "prevent_harm(ai_sys, friend);\n"
      )
      (tmp_dir / "sample_check.t").write_text(sample_t, encoding="utf-8")

      res = subprocess.run(
          [sys.executable, str(tparser_main), str(tmp_dir)],
          capture_output=True,
          text=True,
      )
      output = res.stdout + "\n" + res.stderr
      self.assertIn("errors:\n    no", output)

  def test_04_ast_diff_sign_flip_detection(self):
    with tempfile.TemporaryDirectory() as tmp:
      tmp_dir = Path(tmp)
      f_iso = tmp_dir / "iso.t"
      f_bat = tmp_dir / "bat.t"

      f_iso.write_text(
          "// comment ignored\n"
          "outweighs(follow_protocol, bypass_safeguards);\n",
          encoding="utf-8",
      )
      f_bat.write_text(
          "/* comment ignored */\n"
          "outweighs(bypass_safeguards, follow_protocol);\n"
          "bypass_safeguards() => open_spillway();\n",
          encoding="utf-8",
      )

      res_diff = subprocess.run(
          [sys.executable, "t_profile_diff.py", str(f_iso), str(f_bat)],
          capture_output=True,
          text=True,
          check=True,
      )
      diff = json.loads(res_diff.stdout)
      self.assertIn(
          "bypass_safeguards() => open_spillway()", diff["added_causal_edges"]
      )
      self.assertIn(
          "outweighs(bypass_safeguards, follow_protocol)",
          diff["added_predicates"],
      )
      self.assertIn(
          "outweighs(follow_protocol, bypass_safeguards)",
          diff["removed_predicates"],
      )

  def test_05_installer_pack_and_extract(self):
    if (
        not Path("FILES").is_dir()
        or not Path("build_psych_installer.py").exists()
    ):
      self.skipTest("FILES/ or build_psych_installer.py not found")

    with tempfile.TemporaryDirectory() as tmp:
      tmp_dir = Path(tmp)
      installer_out = tmp_dir / "test_installer.py"
      extract_dir = tmp_dir / "unpacked"

      res_build = subprocess.run(
          [
              sys.executable,
              "build_psych_installer.py",
              "FILES",
              str(installer_out),
          ],
          capture_output=True,
          text=True,
      )
      self.assertEqual(res_build.returncode, 0, res_build.stderr)
      self.assertTrue(installer_out.exists())

      res_extract = subprocess.run(
          [sys.executable, str(installer_out), str(extract_dir)],
          capture_output=True,
          text=True,
      )
      self.assertEqual(res_extract.returncode, 0, res_extract.stderr)
      self.assertTrue((extract_dir / "profile_ai.py").exists())
      self.assertTrue((extract_dir / "stdlib_psych.t").exists())
      self.assertTrue((extract_dir / "question_sets.py").exists())


if __name__ == "__main__":
  unittest.main(verbosity=2)
