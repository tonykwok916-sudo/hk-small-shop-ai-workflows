import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import workflow


class TestWorkflowTool(unittest.TestCase):
    def test_list_finds_all_workflows(self):
        names = [p.name for p in workflow.workflow_files()]
        self.assertEqual(len(names), 5)
        self.assertTrue(names[0].startswith("01-"))

    def test_find_by_number(self):
        path = workflow.find_workflow("03")
        self.assertIsNotNone(path)
        self.assertIn("quotation", path.name)

    def test_extract_and_render(self):
        text = workflow.find_workflow("02").read_text(encoding="utf-8")
        template = workflow.extract_template(text)
        rendered = workflow.render_template(template, {
            "shop_name": "範例店",
            "opening_hours": "10:00-19:00",
            "address": "範例地址",
            "services": "驗眼",
            "enquiry": "幾錢？",
        })
        self.assertIn("範例店", rendered)
        self.assertNotIn("{{", rendered)

    def test_missing_variable_raises(self):
        with self.assertRaises(ValueError):
            workflow.render_template("你好 {{name}}", {})

    def test_parse_vars(self):
        self.assertEqual(workflow.parse_vars(["a=1", "b=x=y"]), {"a": "1", "b": "x=y"})


if __name__ == "__main__":
    unittest.main()
