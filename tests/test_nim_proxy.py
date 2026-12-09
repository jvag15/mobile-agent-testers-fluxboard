"""scripts/nim_proxy.sh: the local proxy that lets an agent run on an NVIDIA NIM model (llm_base_url=nim)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts/nim_proxy.sh"
WORKFLOW = (ROOT / ".github/workflows/agent-testers.yml").read_text(encoding="utf-8")


def run(model, **extra):
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "nim.yaml"
        env = dict(os.environ, NIM_MODEL=model, NIM_CONFIG=str(cfg), **extra)
        out = subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True, cwd=tmp)
        return out, cfg


class NimProxy(unittest.TestCase):
    def test_config_maps_the_model_and_reads_the_key_from_the_environment(self):
        out, _ = run("meta/llama-3.2-90b-vision-instruct", NIM_PRINT_CONFIG="1")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('model: "nvidia_nim/meta/llama-3.2-90b-vision-instruct"', out.stdout)
        self.assertIn('api_key: "os.environ/NVIDIA_NIM_API_KEY"', out.stdout)
        self.assertIn("drop_params: true", out.stdout)

    def test_a_model_id_cannot_inject_yaml_or_shell(self):
        for bad in ('x"\nmaster_key: "y', "a b", "$(id)", "x;y"):
            out, _ = run(bad, NIM_PRINT_CONFIG="1")
            self.assertNotEqual(out.returncode, 0, bad)

    def test_it_refuses_to_start_without_the_key(self):
        out, _ = run("org/model", NVIDIA_NIM_API_KEY="")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("NVIDIA_NIM_API_KEY", out.stderr)

    def test_the_workflow_points_the_agent_at_the_proxy_only_when_asked(self):
        self.assertIn("inputs.llm_base_url == 'nim' && 'http://127.0.0.1:4000' || inputs.llm_base_url", WORKFLOW)
        self.assertIn("if: inputs.llm_base_url == 'nim'", WORKFLOW)
        # the key is given to the proxy step alone, never to the agent's step
        self.assertEqual(WORKFLOW.count("NVIDIA_NIM_API_KEY: ${{ secrets.NVIDIA_NIM_API_KEY }}"), 1)


if __name__ == "__main__":
    unittest.main()
