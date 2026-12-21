"""Exercise the polling boundary without a physical inverter or Home Assistant."""

import ast
import asyncio
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

ROOT = Path(__file__).resolve().parents[1] / "custom_components/sunways_local"
spec = importlib.util.spec_from_file_location("quality", ROOT / "quality.py")
quality = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quality)


class PollFailed(Exception):
    pass


def poll():
    path = ROOT / "coordinator.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    owner = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                 and node.name == "SunwaysLocalCoordinator")
    method = next(node for node in owner.body if isinstance(node, ast.AsyncFunctionDef)
                  and node.name == "_async_update_data")
    context = dict(asyncio=asyncio, InverterError=OSError, UpdateFailed=PollFailed,
                   normalize_runtime=quality.normalize_runtime, Any=object)
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"), context)
    return context[method.name]


class RuntimeTests(unittest.IsolatedAsyncioTestCase):
    def test_partial_readings_keep_zero_and_false(self):
        raw = {"pac": 0, "running": False, "mode": "night", "temp": float("inf"), "extra": 7}
        self.assertEqual(quality.normalize_runtime(raw, {"pac", "running", "mode", "temp"}),
                         {"pac": 0, "running": False, "mode": "night", "temp": None})
        for value in (0, False):
            self.assertIs(quality.normalize_runtime({"only": value}, {"only"})["only"], value)

    def test_no_supported_value_is_a_failed_poll(self):
        for raw in (None, [], {}, {"unknown": 10}, {"pac": None}, {"pac": " "},
                    {"pac": float("nan")}, {"pac": 10**400}, {"pac": {}}):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                quality.normalize_runtime(raw, {"pac"})

    async def test_unavailable_then_recovery_and_private_error(self):
        read = AsyncMock(side_effect=[None, {}, OSError("device.invalid"), {"pac": 42}])
        coordinator = SimpleNamespace(inverter=SimpleNamespace(read_runtime_data=read),
                                      sensor_by_id={"pac": object()})
        update = poll()
        for _ in range(3):
            with self.assertRaises(PollFailed) as failure:
                await update(coordinator)
            self.assertNotIn("device.invalid", str(failure.exception))
            self.assertTrue(failure.exception.__suppress_context__)
        self.assertEqual(await update(coordinator), {"pac": 42})
