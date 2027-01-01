"""python3 -m unittest, depuis le dossier web."""
import unittest
from unittest import mock
from yt_dlp.utils import DownloadError
from playdrop_web import with_retries, youtube_url

V, L = "jNQXAC9IVRw", "PLzH6n4zXuckpfMu_4Ff8E7Z1behQks5ba"


class YoutubeUrl(unittest.TestCase):
    def test_accepted(self):
        watch, playlist = f"https://www.youtube.com/watch?v={V}", f"https://www.youtube.com/playlist?list={L}"
        self.assertEqual(youtube_url(f" https://youtu.be/{V}?si=abc "), watch)
        self.assertEqual(youtube_url(f"https://m.youtube.com/shorts/{V}"), watch)
        self.assertEqual(youtube_url(f"https://music.youtube.com/playlist?list={L}&si=x"), playlist)
        self.assertEqual(youtube_url(f"https://www.youtube.com/watch?v={V}&list={L}&index=3"), f"{watch}&list={L}")

    def test_refused(self):
        for bad in ("", "bonjour", "http://127.0.0.1/watch?v=" + V, "https://youtube.com.evil.test/watch?v=" + V,
                    "https://youtube.com@evil.test/watch?v=" + V, "file:///etc/passwd", "https://www.youtube.com/",
                    "https://www.youtube.com/watch?v=../../etc", "http://[bad/watch?v=" + V):
            self.assertIsNone(youtube_url(bad), bad)


@mock.patch("time.sleep")
class Retries(unittest.TestCase):
    CUT = DownloadError("ERROR: unable to download video data: HTTP Error 403: Forbidden")

    def test_cut_video_is_resumed(self, _):
        download = mock.Mock(side_effect=[self.CUT, self.CUT, "ok"])
        self.assertEqual(with_retries(download), "ok")

    def test_gives_up(self, _):
        for error, calls in ((self.CUT, 3), (DownloadError("ERROR: Private video"), 1)):
            download = mock.Mock(side_effect=error)
            self.assertRaises(DownloadError, with_retries, download)
            self.assertEqual(download.call_count, calls)


if __name__ == "__main__":
    unittest.main()
