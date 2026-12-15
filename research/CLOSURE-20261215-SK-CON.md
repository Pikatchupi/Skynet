# SK-CON — 2026-12-15

User decision: retain eight slots for current user population; defer further scaling and simultaneous long-context stress tests until future model evaluations.

CT250 skynet-inference.service drop-in /etc/systemd/system/skynet-inference.service.d/90-lab-concurrency.conf overrides ExecStart with `/opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 8 --health-loading 503`. Original unit remains max-running 1. Backups /root/skynet-lab/concurrency-2slots.conf.bak and concurrency-4slots.conf.bak. Restore selected backup to drop-in, daemon-reload and restart when idle. No model or other parameter changed. Basalt 0.7.2 commit 4dfb546fd5 per engine metrics, qwen4-base, Q4_K_XL, DFlash2 spec8, context65536, KV int8, continuous batching. Health loaded true. Eight-slot configured elastic ceiling 524288, not validated simultaneous capacity.

Four-slot benchmark: solo long 39.133s 4094 streaming chunks; three longs + short: short TTFT .127s total .667s; four longs + short: short TTFT63.918s total64.307s. No request errors or recorded preemptions. Two-slot baseline in earlier Herminio checkpoint.

Eight-slot benchmark API usage (long prompts about 49–52 tokens, max completion4096, reasoning low; short prompt30 tokens, max64; short submitted 2s after longs):

|Longs|Aggregate long completion tokens/s|Short first delta s|Short first visible s|Short total s|
|---:|---:|---:|---:|---:|
|1|105.66|-|-|-|
|3|153.23|.142|.723|.786|
|4|161.00|.129|.438|.451|
|5|179.89|.108|.709|.758|
|7|191.36|.218|.567|.590|
|8|192.74|110.236|114.486|114.551|

29 long requests + 5 concurrent short requests + 1 isolated short = 35 requests, zero reported errors (all long completions ended at length, content correctness not evaluated). Isolated short .471s first delta, .745s visible, .761s total. Max sampled GPU temp62C, power154.327W, final VRAM14853MiB, RAM37464MiB, expert slots5755 initial /4804 final, engine free VRAM965MiB, zero recorded preemptions; final idle. C5 sampled extra active request beyond benchmark expected count late in run; possible external traffic or scheduler behavior, attribution unresolved. Single pass per workload, repeated prompts/cache reuse possible, not a controlled statistical comparison. Reasoning can delay visible text substantially (max observed140.522s). Saturation queue remains, eight slots do not guarantee low latency under overload. No production security claims. No new GPU purchase.

Decision: PASS functional short-input concurrency; retain eight slots for current usage. Long-context concurrency, 16-slot experiment, quality and further tuning deferred. No further changes requested.
