# reddit-post-reader

A small, read-only script that reads one public Reddit post by URL: title, body, media link and top comments.

I am a journalist and I use it to quote and credit Reddit posts accurately in my articles, with a link back to the original thread.

## What it does

- Authenticates with Reddit's OAuth application-only flow (`client_credentials`).
- Makes two requests per post: one for the token, one for `/comments/<id>`.
- Prints to stdout. It stores nothing.

## What it never does

- Post, comment, vote, send messages or act as a user.
- Crawl subreddits or collect data in bulk.
- Keep content that was deleted from Reddit.

## Usage

```sh
export REDDIT_CLIENT_ID=... REDDIT_CLIENT_SECRET=... REDDIT_USERNAME=...
python3 reddit_post.py https://www.reddit.com/r/<sub>/comments/<id>/
python3 reddit_post.py <url> --comments 20 --json
```

Python 3.10+, standard library only. Tests: `python3 -m unittest`.
