import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from core import evaluate, digest

HERE=Path(__file__).resolve().parent
CASES=json.loads((HERE/"cases.json").read_text(encoding="utf-8"))
class ContractTests(unittest.TestCase):
    def check_case(self, index):
        value, expected=CASES[index]
        if expected is None:
            with self.assertRaises((ValueError,TypeError,KeyError)):
                evaluate(value)
        else:
            result=evaluate(value)
            self.assertIsInstance(result,dict)
            for key, item in expected.items():
                self.assertEqual(result[key],item,key)
    def test_cli_example(self):
        p=subprocess.run([sys.executable,str(HERE/"tool.py"),str(HERE/"example.json")],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),evaluate(CASES[0][0]))
    def test_invalid_json_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.json"; p.write_text('{"a":1,"a":2}')
            out=subprocess.run([sys.executable,str(HERE/"tool.py"),str(p)],capture_output=True,text=True)
            self.assertEqual(out.returncode,2); self.assertFalse(out.stdout)
    def test_unknown_field(self):
        data=dict(CASES[0][0]); data["unknown_field_zz"]=True
        with self.assertRaises(ValueError): evaluate(data)
def make_case(index):
    def run(self): self.check_case(index)
    return run
for index in range(len(CASES)):
    setattr(ContractTests,f"test_case_{index+1:02d}",make_case(index))

class StatefulTests(unittest.TestCase):
    def test_digest_stable_under_field_order(self):
        d={"schemas":{"work":{"a":{"kind":"text"},"b":{"kind":"integer"}}},"workflow":"work","params":{"a":"ok","b":1},"request_id":"one"}
        first=evaluate(d); d["params"]={"b":1,"a":"ok"}
        self.assertEqual(first["digest"],evaluate(d)["digest"])
        d["params"]["b"]=2
        self.assertNotEqual(first["digest"],evaluate(d)["digest"])
