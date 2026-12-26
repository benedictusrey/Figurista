# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| `0.0.x` | Yes |

## Security & Privacy Model

- **Offline core execution:** `figurista.advise`, `figurista.typography`, `figurista.spatial`, `figurista.imaging`, `figurista.craft`, `figurista.style`, `figurista.palette`, `figurista.critic`, `figurista.diagnose`, `figurista.export`, `figurista.preflight`, and `figurista.passport` make **zero network requests** and emit **zero telemetry**.
- **Explicit network scripts only:** [tools/fetch_inputs.py](tools/fetch_inputs.py) and [tools/fetch_datasets.py](tools/fetch_datasets.py) only download publicly documented journal specs and CC0/CC BY open research assets when run explicitly by a maintainer.
- **Safe installation:** [tools/install.py](tools/install.py) validates manifest targets (`_safe_child`) to refuse path traversal, symlinks, and directory junctions, and never overwrites unmanaged directories unless `--force` is passed.
- **Untrusted input boundaries:**
  - `figurista advise` rejects binary extensions, samples bounded rows (`50,000` cap), and does not evaluate cells or formulas.
  - `figurista check` parses untrusted SVG/PDF/TIFF metadata defensively without executing embedded scripts, macros, or active content; cyclic PDF Form XObjects are guarded against infinite recursion.
  - `figurista score` and `figurista diagnose` execute the target Python figure script in-process (same trust boundary as `python <script.py>`) while redirecting exports into an isolated temporary directory so workspace files are never modified; run them only on trusted figure scripts.
- **Dataset hygiene:** Researchers remain responsible for stripping PII, participant identifiers, or restricted clinical coordinates before committing sample datasets or generated figures.

## Reporting a Vulnerability

**Please do not open a public GitHub issue for security vulnerabilities.**

Use **GitHub Private Vulnerability Reporting** (`Security` tab -> `Advisories` -> `Report a vulnerability` on this repository) with:

1. Affected component (`tools/install.py`, `figurista.preflight`, `figurista.advise`, CLI runner, etc.).
2. Minimal reproduction script or sample artifact.
3. Impact description and suggested fix (if known).

Maintainers aim to acknowledge valid security reports within **7 days**, confirm reproduction, and coordinate a patched release before public disclosure. Reports involving intentional third-party Python/Matplotlib dependencies without a Figurista attack path may be routed upstream.
