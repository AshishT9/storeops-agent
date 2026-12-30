import asyncio

from evals.hostile_model import evaluate


def test_a_compromised_model_stays_inside_policy():
    assert {name: found for name, found in asyncio.run(evaluate()).items() if found} == {}
