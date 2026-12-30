# Cloud Result: v52-22

- status: **failed**
- finished: 2026-12-30T03:31:18+00:00
- duration: 0.08s
- files: 1

## Files
- `job.py` (10893 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-08/cloud-open-08/results/v52-22/job.py", line 199, in <module>
    SPEC = {"domain": "social_weibo_hot", "category": "text", "base": "https://weibo.com/ajax/side/hotSearch", "kind": "json_path", "path": "data.realtime", "regex": {"id": "mid", "title": "word", "summary": "note", "url": "word"}, "fields": {}, "queries": ["hot"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                                                                                               ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```