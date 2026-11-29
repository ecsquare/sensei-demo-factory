# sensei-demo-factory

A tiny URL shortener, grown by coding agents, used as the demo **Factory** for [Sensei](https://github.com/ecsquare/sensei-bot).

```
python3 shortener.py        # serves on :8000
curl -X POST localhost:8000/ -d 'https://fly.io'   # -> short code
curl -i localhost:8000/<code>                      # -> 302 redirect
```
