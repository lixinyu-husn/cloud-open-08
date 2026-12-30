# Cloud Result: v52-52

- status: **failed**
- finished: 2026-12-30T03:38:43+00:00
- duration: 0.04s
- files: 1

## Files
- `job.py` (10895 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-08/cloud-open-08/results/v52-52/job.py", line 199, in <module>
    SPEC = {"domain": "software_bfsu_mirror", "category": "software", "base": "https://mirrors.bfsu.edu.cn/", "kind": "html_regex", "path": "", "regex": "href=\"([A-Za-z0-9_.+-]+)/\"", "fields": {}, "queries": ["mirror"], "pages": 1, "cloud": true, "bot": false, "prefix": "https://mirrors.bfsu.edu.cn/", "opts": {}, "note": "新增北外镜像"}
                                                                                                                                                                                                                                                   ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```