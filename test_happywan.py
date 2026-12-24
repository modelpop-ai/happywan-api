"""Offline unit tests for happywan.py (guards, auth-strip, transient retry, explicit timeout)."""

from __future__ import annotations

import unittest
from unittest import mock

import happywan


class HappyWanSDKTests(unittest.TestCase):
    def test_download_headers_strip_auth_on_third_party_or_http(self) -> None:
        self.assertIn("Authorization", happywan.build_download_headers("https://modelpop.dev/v1/videos/h1/content", "sk-secret"))
        self.assertIn("Authorization", happywan.build_download_headers("https://cdn.modelpop.dev/h1.mp4", "sk-secret"))
        self.assertNotIn("Authorization", happywan.build_download_headers("https://s3.amazonaws.com/bucket/h1.mp4", "sk-secret"))
        self.assertNotIn("Authorization", happywan.build_download_headers("http://modelpop.dev/h1.mp4", "sk-secret"))
        self.assertNotIn("Authorization", happywan.build_download_headers("https://notmodelpop.dev/h1.mp4", "sk-secret"))

    def test_payload_and_preflight_guards(self) -> None:
        auto_body = happywan.build_happywan_payload(
            prompt="Forest dawn drone shot",
            resolution="480p",
            duration=-1,
            first_frame="https://example.com/start.png",
            refs=["https://example.com/ref1.png"],
        )
        self.assertEqual(auto_body["model"], "happywan")
        self.assertEqual(auto_body["resolution"], "480P")
        self.assertEqual(auto_body["duration"], -1)
        self.assertEqual(auto_body["first_frame"], "https://example.com/start.png")
        self.assertEqual(auto_body["reference_images"], ["https://example.com/ref1.png"])

        long_body = happywan.build_happywan_payload(prompt="Long take", resolution="1080P", duration=45)
        self.assertEqual(long_body["duration"], 45)

        for bad_dur in (0, 1, 46, True):
            with self.assertRaises(ValueError):
                happywan.build_happywan_payload(prompt="test", duration=bad_dur)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            happywan.build_happywan_payload(prompt="test", resolution="4K")
        with self.assertRaises(ValueError):
            happywan.build_happywan_payload(prompt="test", first_frame="data:image/png;base64,AAA")
        with self.assertRaises(ValueError):
            happywan.build_happywan_payload(prompt="test", refs=["http://example.com/r.png"])

    def test_transient_poll_error_retries_and_succeeds(self) -> None:
        responses = [
            {"id": "hw_1", "status": "queued"},
            happywan.TransientAPIError("Non-JSON 503 HTML"),
            {"id": "hw_1", "status": "completed", "video_url": "https://modelpop.dev/v1/media/hw_1.mp4"},
        ]

        def fake_request(*args, **kwargs):
            nxt = responses.pop(0)
            if isinstance(nxt, Exception):
                raise nxt
            return nxt

        with mock.patch.object(happywan, "_request_json", side_effect=fake_request), mock.patch.object(happywan.time, "sleep"):
            out = happywan.generate_happywan_video(prompt="Pine forest", resolution="720P", duration=5, api_key="sk-test", poll_interval=1, timeout_seconds=30)
        self.assertEqual(out["task_id"], "hw_1")
        self.assertEqual(out["video_url"], "https://modelpop.dev/v1/media/hw_1.mp4")
        self.assertEqual(out["estimated_cost_usd"], 0.28)

    def test_timeout_raises_explicit_timeout_error_never_silent_success(self) -> None:
        clock = iter([2000.0, 2000.0, 2001.0, 2002.0, 2005.0, 2006.0])

        with mock.patch.object(happywan, "_request_json", return_value={"id": "hw_slow", "status": "processing"}), \
             mock.patch.object(happywan.time, "sleep"), \
             mock.patch.object(happywan.time, "time", side_effect=lambda: next(clock, 3000.0)):
            with self.assertRaises(TimeoutError) as ctx:
                happywan.generate_happywan_video(prompt="Slow forest", duration=5, api_key="sk-test", poll_interval=1, timeout_seconds=3)
        self.assertIn("hw_slow", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
