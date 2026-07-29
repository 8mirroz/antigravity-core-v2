#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import unittest
import os
import json

class GrokAdapter:
    def __init__(self, api_key=None, model_alias="xai/grok-beta:disabled"):
        self.api_key = api_key or os.getenv("XAI_API_KEY", "")
        self.model_alias = model_alias

    def preflight_check(self):
        """
        Fail-closed preflight check: aborts if no key is present or model is disabled.
        """
        if not self.api_key:
            raise ValueError("Preflight check FAILED: XAI_API_KEY is missing or empty. Fail-closed.")
        if "disabled" in self.model_alias:
            raise ValueError(f"Preflight check FAILED: Model alias '{self.model_alias}' is disabled. Fail-closed.")
        return True

    def serialize_request(self, prompt, system_prompt=None):
        # 1. Enforce preflight guard
        self.preflight_check()

        # 2. Serialize payload according to the xAI chat completions API spec
        payload = {
            "model": "grok-beta",
            "messages": [],
            "temperature": 0.2
        }

        if system_prompt:
            payload["messages"].append({"role": "system", "content": system_prompt})

        payload["messages"].append({"role": "user", "content": prompt})
        return json.dumps(payload)


class TestGrokAdapter(unittest.TestCase):
    def test_fail_closed_on_missing_key(self):
        adapter = GrokAdapter(api_key="", model_alias="xai/grok-beta")
        with self.assertRaises(ValueError) as ctx:
            adapter.serialize_request("Hello Grok")
        self.assertIn("XAI_API_KEY is missing", str(ctx.exception))

    def test_fail_closed_on_disabled_model(self):
        adapter = GrokAdapter(api_key="valid-mock-key-12345", model_alias="xai/grok-beta:disabled")
        with self.assertRaises(ValueError) as ctx:
            adapter.serialize_request("Hello Grok")
        self.assertIn("is disabled", str(ctx.exception))

    def test_successful_serialization_when_configured(self):
        # When both are valid and enabled
        adapter = GrokAdapter(api_key="valid-mock-key-12345", model_alias="xai/grok-beta")
        payload_str = adapter.serialize_request("Render a 3D standard cube", system_prompt="You are a Three.js assistant")

        payload = json.loads(payload_str)
        self.assertEqual(payload["model"], "grok-beta")
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertEqual(payload["messages"][0]["content"], "You are a Three.js assistant")
        self.assertEqual(payload["messages"][1]["role"], "user")
        self.assertEqual(payload["messages"][1]["content"], "Render a 3D standard cube")

if __name__ == "__main__":
    unittest.main()
