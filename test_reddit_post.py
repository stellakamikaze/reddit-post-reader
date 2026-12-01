import unittest

from reddit_post import parse, post_id

LISTING = [
    {"data": {"children": [{"kind": "t3", "data": {
        "title": "T", "author": "a", "subreddit_name_prefixed": "r/x", "created_utc": 1,
        "permalink": "/r/x/comments/abc12/t/", "selftext": "", "domain": "v.redd.it",
        "score": 5, "num_comments": 2, "url_overridden_by_dest": "https://v.redd.it/zz",
        "secure_media": {"reddit_video": {"fallback_url": "https://v.redd.it/zz/DASH_720.mp4"}}}}]}},
    {"data": {"children": [
        {"kind": "t1", "data": {"author": "b", "score": 3, "body": "c1"}},
        {"kind": "more", "data": {}},
        {"kind": "t1", "data": {"author": "c", "score": 1, "body": "c2"}}]}},
]


class TestReader(unittest.TestCase):
    def test_post_id(self):
        self.assertEqual(post_id("https://www.reddit.com/r/GeminiAI/comments/1y5zs5t/so_how/"), "1y5zs5t")
        self.assertEqual(post_id("t3_1y5zs5t"), "1y5zs5t")

    def test_parse(self):
        p = parse(LISTING, 1)
        self.assertEqual(p["media"], "https://v.redd.it/zz/DASH_720.mp4")
        self.assertEqual([c["body"] for c in p["comments"]], ["c1"])
        self.assertEqual(p["permalink"], "https://www.reddit.com/r/x/comments/abc12/t/")


if __name__ == "__main__":
    unittest.main()
