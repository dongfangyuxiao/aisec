from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from worker.adapters.gitleaks import GitleaksAdapter
from worker.adapters.promptfoo import PromptfooAdapter
from worker.adapters.trivy import TrivyAdapter


class DummyTask:
    id = 1


class DummyAsset:
    repo_url = None
    image_ref = None


def test_promptfoo_adapter_returns_result():
    result = PromptfooAdapter().run(DummyTask(), asset=DummyAsset())
    assert result['risk_category'] == 'prompt_injection'


def test_gitleaks_adapter_fallback_returns_result():
    result = GitleaksAdapter().run(DummyTask(), asset=DummyAsset())
    assert 'risk_category' in result


def test_trivy_adapter_fallback_returns_result():
    result = TrivyAdapter().run(DummyTask(), asset=DummyAsset())
    assert 'risk_category' in result
