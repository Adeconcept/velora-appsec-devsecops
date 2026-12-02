# Assessment evidence

**Checkpoint 2 manual evidence.** The [analyst observation record](manual/analyst-observations.md) documents eleven manually exercised cases in Kali and identifies AS-009 as automated-only. It includes a per-case evidence sufficiency decision and the [reviewed screenshots and evidence gaps](manual/README.md).

The quiet baseline invocation (python -m pytest -q) reported **38 passed in 2.69s**. A separate verbose invocation (python -m pytest -v --color=no) reported **38 passed in 2.77s**. Both exercised the same baseline suite. The [automated transcript](automated/baseline.txt) records the 27 November 2026 verbose pytest run on Darwin arm64 / Python 3.12.14 at b01e77e5e0af69fb2fe58a38cd14dc22ac7e8d5a. The absolute checkout path is redacted. Each node ID identifies its exact test inputs and assertions in the baseline source.

The [previous regression transcript](automated/milestone-3.txt) records 42 passing cases at f1d3d8f, including exact idle cutoff and stored-profile encoding.

The [final regression transcript](automated/final-review.txt) records **43 passed in 2.98s** at `b8489c4`, including public and private requests with the same invalid cookie. The [additional evidence guide](manual/additional-evidence.md) preserves the two new captions.

For manual observations use one record per comparison, named AS-xxx-E01, E02 and so on. Record date/time and zone, tested SHA, OS, Python, Burp/browser versions, synthetic actor, initial object state, method, route, expected result, observed status, relevant response text, persisted state and interpretation. Link the sanitized request/response excerpts or cropped screenshot. Use labels for changing session values. Distinguish browser navigation, source review, and pytest evidence.

Strip Cookie, Set-Cookie and password/CSRF field values including hidden HTML inputs. Redact personal paths, proxy metadata and unrelated traffic. Inspect response bodies and screenshots as well as headers. Store raw captures outside Git. Share sanitized text excerpts preferentially. Evidence IDs in the test plan reserve filenames; they do not imply an artifact exists.
