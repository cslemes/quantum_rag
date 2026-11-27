from unittest.mock import Mock

import pytest

from qcagent import live
from qcagent.graph import build_graph
from qcagent.llm.base import LLMResponse
from qcagent.nodes.planner import make_planner_node


def test_malformed_planner_ends_real_graph():
    client = Mock()
    client.generate.return_value = LLMResponse(
        text="invalid", input_tokens=1, output_tokens=1, cost_usd=0, latency_s=0, model_id="stub"
    )

    def forbidden(state):
        pytest.fail("a downstream node ran after planner aborted")

    graph = build_graph(
        planner_node=make_planner_node(client, seed=1),
        retriever_node=forbidden,
        generator_node=forbidden,
        static_check_node=forbidden,
        assertion_check_node=forbidden,
        semantic_check_node=forbidden,
        resource_check_node=forbidden,
        critic_node=forbidden,
    )
    result = graph.invoke({"task_id": "bad", "spec": "Prepare three qubits", "iteration": 0})
    assert result["status"] == "aborted"
    assert result["error_history"][0].error_type == "MalformedPlannerResponse"
    assert client.generate.call_count == 1


@pytest.mark.parametrize("override", [False, True])
def test_each_role_receives_its_selected_client(monkeypatch, override):
    fallback = Mock()
    roles = {role: Mock() for role in ("planner", "generator", "critic")}
    seen = {}

    def factory(role):
        def make(client, **kwargs):
            seen[role] = client
            return lambda state: {}

        return make

    for role in roles:
        monkeypatch.setattr(live, f"make_{role}_node", factory(role))
    for name in (
        "make_retriever_node",
        "make_static_check_node",
        "make_assertion_check_node",
        "make_semantic_check_node",
        "make_resource_check_node",
    ):
        monkeypatch.setattr(live, name, lambda *args, **kwargs: lambda state: {})
    monkeypatch.setattr(live, "build_graph", lambda **kwargs: kwargs)
    options = {f"{role}_llm": client for role, client in roles.items()} if override else {}
    services = live.LiveServices(
        llm=fallback, qdrant=Mock(), embedder=Mock(), pool=Mock(), **options
    )
    live.build_live_graph(services, seed=1, max_iter=3)
    for role in roles:
        assert seen[role] is (roles[role] if override else fallback)
