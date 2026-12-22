import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / ".github/actions/web-mutation-targets/targets.py"


class WebMutationTargets(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.write("src/domain/cart.ts", "export const cart = 1;\n")
        self.write("src/domain/price.ts", "export const price = 1;\n")
        self.write("src/ui/view.ts", "export const view = 1;\n")
        self.write("tests/domain/cart.test.ts", "import { price } from '../../src/domain/price';\n")
        self.write(
            "tests/checkout.test.ts",
            "import { cart } from '../src/domain/cart';\nimport { price } from \"@/domain/price\";\n",
        )
        self.commit("base")
        self.git("switch", "-q", "-c", "pr")

    def git(self, *args: str) -> None:
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false")
        subprocess.run(["git", *identity, *args], cwd=self.repo, check=True)

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def write(self, path: str, text: str) -> None:
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def append(self, path: str) -> None:
        self.write(path, (self.repo / path).read_text() + "// edited\n")

    def targets(self, include: str = "^src/", exclude: str = "^src/ui/") -> str:
        self.commit("change")
        env = {**os.environ, "INCLUDE": include, "EXCLUDE": exclude}
        command = [sys.executable, str(SCRIPT), "main"]
        return subprocess.run(
            command, cwd=self.repo, env=env, check=True, capture_output=True, text=True
        ).stdout.strip()

    def test_a_changed_source_counts(self) -> None:
        self.append("src/domain/price.ts")
        self.assertEqual(self.targets(), "src/domain/price.ts")

    def test_a_test_counts_through_the_source_at_its_mirrored_path_only(self) -> None:
        self.append("tests/domain/cart.test.ts")
        self.assertEqual(self.targets(), "src/domain/cart.ts")

    def test_a_test_in_another_folder_finds_its_source_among_its_imports(self) -> None:
        self.write(
            "tests/price.test.ts",
            "import '../src/domain/cart';\nconst p = await import('../src/domain/price');\n",
        )
        self.assertEqual(self.targets(), "src/domain/price.ts")

    def test_a_dotted_test_name_belongs_to_the_shorter_source(self) -> None:
        self.write("tests/domain/cart.restore.test.ts", "import '../../src/domain/price';\n")
        self.assertEqual(self.targets(), "src/domain/cart.ts")

    def test_a_test_named_after_no_source_counts_through_every_import(self) -> None:
        self.append("tests/checkout.test.ts")
        self.assertEqual(self.targets(), "src/domain/cart.ts,src/domain/price.ts")

    def test_a_deleted_test_counts_through_the_imports_it_had(self) -> None:
        (self.repo / "tests/checkout.test.ts").unlink()
        self.assertEqual(self.targets(), "src/domain/cart.ts,src/domain/price.ts")

    def test_a_test_whose_own_source_is_left_out_brings_nothing_else(self) -> None:
        self.write("tests/ui/view.test.ts", "import '../../src/domain/price';\n")
        self.assertEqual(self.targets(), "")

    def test_a_file_moved_untouched_does_not_count(self) -> None:
        self.git("mv", "tests/checkout.test.ts", "tests/order.test.ts")
        self.git("mv", "src/domain/price.ts", "src/domain/cost.ts")
        self.assertEqual(self.targets(), "")

    def test_a_file_moved_and_edited_counts(self) -> None:
        self.git("mv", "src/domain/price.ts", "src/domain/cost.ts")
        self.append("src/domain/cost.ts")
        self.assertEqual(self.targets(), "src/domain/cost.ts")

    def test_only_files_matching_a_line_of_include_and_none_of_exclude_count(self) -> None:
        for path in ("src/domain/cart.ts", "src/domain/price.ts", "src/ui/view.ts"):
            self.append(path)
        self.write("src/domain/types.d.ts", "export {};\n")
        self.write("README.md", "hi\n")
        self.assertEqual(
            self.targets("^src/domain/\n^src/ui/\n", "/price\\.ts$\n\n/other\\.ts$\n"),
            "src/domain/cart.ts,src/ui/view.ts",
        )

    def test_javascript_sources_and_tests_count_too(self) -> None:
        self.write("src/lib/slot.js", "export const slot = 1;\n")
        self.commit("base with javascript")
        self.git("branch", "-f", "main")
        self.write("tests/lib/slot.test.js", "import '../../src/domain/price';\n")
        self.assertEqual(self.targets(), "src/lib/slot.js")

    def test_a_test_under_scripts_belongs_to_the_script(self) -> None:
        self.write("scripts/seed.mjs", "export const seed = 1;\n")
        self.commit("base with a script")
        self.git("branch", "-f", "main")
        self.write("tests/scripts/seed.test.ts", "import '../../src/domain/price';\n")
        self.assertEqual(self.targets("^src/\n^scripts/\n"), "scripts/seed.mjs")

    def test_an_empty_include_fails_instead_of_mutating_nothing(self) -> None:
        self.append("src/domain/price.ts")
        with self.assertRaises(subprocess.CalledProcessError):
            self.targets(include="\n")


if __name__ == "__main__":
    unittest.main()
