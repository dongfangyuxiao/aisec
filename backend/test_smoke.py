from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_main_flow():
    suffix = uuid4().hex[:8]

    assert client.get('/health').status_code == 200

    project_resp = client.post('/api/projects', json={'name': f'Demo-{suffix}', 'code': f'demo-{suffix}', 'description': 'demo'})
    assert project_resp.status_code == 200
    project_id = project_resp.json()['data']['id']

    asset_resp = client.post('/api/assets', json={'project_id': project_id, 'name': f'Asset-{suffix}', 'type': 'rag_system', 'endpoint': 'http://localhost'})
    assert asset_resp.status_code == 200
    asset_id = asset_resp.json()['data']['id']

    benchmark_resp = client.post('/api/benchmarks', json={'project_id': project_id, 'name': f'Prompt Injection-{suffix}', 'category': 'prompt_injection', 'default_engine': 'promptfoo'})
    assert benchmark_resp.status_code == 200
    benchmark_id = benchmark_resp.json()['data']['id']

    plan_resp = client.post('/api/test-plans', json={'project_id': project_id, 'name': f'Plan-{suffix}', 'asset_ids': [asset_id], 'benchmark_ids': [benchmark_id], 'engine_scope': ['promptfoo']})
    assert plan_resp.status_code == 200
    plan_id = plan_resp.json()['data']['id']

    run_resp = client.post(f'/api/test-plans/{plan_id}/run', json={'trigger_type': 'manual'})
    assert run_resp.status_code == 200
