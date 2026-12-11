import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from check_pbir_binding import main


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = Path(self.temp.name) / "app"
        self.report = self.app / "05-rapport" / "rpt_app.Report"
        (self.report / "definition").mkdir(parents=True)
        self.spec = Path(self.temp.name) / "target.yaml"
        self.write_spec("../sm_{app_slug}.SemanticModel")

    def write_spec(self, path):
        self.spec.write_text(f'dataset_reference: byPath\ndataset_path: "{path}"\n')

    def bind(self, relative, create_model=True):
        target = self.report / relative
        if create_model:
            target.mkdir(parents=True, exist_ok=True)
            (target / "definition.pbism").write_text('{"version":"4.2"}')
        (self.report / "definition.pbir").write_text(json.dumps({
            "datasetReference": {"byPath": {"path": relative}}
        }))

    def check(self, expected):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            actual = main(str(self.report), str(self.spec))
        self.assertEqual(actual, expected, output.getvalue())

    def test_existing_sibling_and_lab04_model_are_accepted(self):
        for path in ("../sm_app.SemanticModel", "../../04-modele/sm_app.SemanticModel"):
            with self.subTest(path=path):
                self.bind(path)
                self.check(0)

    def test_missing_lab04_model_is_rejected(self):
        self.bind("../../04-modele/sm_app.SemanticModel", create_model=False)
        self.check(1)

    def test_wrong_app_or_location_is_rejected_even_if_model_exists(self):
        for path in (
            "../../04-modele/sm_other.SemanticModel",
            "../../other/04-modele/sm_app.SemanticModel",
            "../../../other/04-modele/sm_app.SemanticModel",
        ):
            with self.subTest(path=path):
                self.bind(path)
                self.check(1)

    def test_explicit_custom_spec_path_is_still_enforced(self):
        self.write_spec("../approved/sm_{app_slug}.SemanticModel")
        self.bind("../../04-modele/sm_app.SemanticModel")
        self.check(1)
        self.bind("../approved/sm_app.SemanticModel")
        self.check(0)

    def test_lab04_exception_is_not_allowed_outside_lab05(self):
        self.report = self.app / "other-lab" / "rpt_app.Report"
        (self.report / "definition").mkdir(parents=True)
        self.bind("../../04-modele/sm_app.SemanticModel")
        self.check(1)


if __name__ == "__main__":
    unittest.main()
