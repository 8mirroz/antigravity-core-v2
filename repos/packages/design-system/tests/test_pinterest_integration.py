import os
import asyncio
import unittest

from antigravity_design_system.adaptive_system import AdaptiveDesignSystem
class PinterestIntegrationTests(unittest.TestCase):
    def test_adaptive_system_does_not_fetch_pinterest(self) -> None:
        async def run() -> None:
            """
            Test that the design system correctly uses mock Pinterest inspiration
            when the client is not authenticated.
            """
            ds = AdaptiveDesignSystem()

            output = await ds.generate(
                product_type="landing_page",
                style="modern-minimal",
            )

            self.assertEqual(output.source_used, "local_locked")
            self.assertFalse(any(comp.source == "pinterest" for comp in output.components))

        asyncio.run(run())



if __name__ == "__main__":
    unittest.main()
