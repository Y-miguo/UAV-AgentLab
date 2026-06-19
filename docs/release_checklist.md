# Release Checklist

## Required Files

- `README.md`
- `LICENSE`
- `CONTRIBUTING.md`
- `CITATION.cff`
- `paper/citation.bib`
- `docs/quickstart.md`
- `docs/mission_dsl.md`
- `docs/benchmark.md`
- `docs/ollama_setup.md`
- `docs/dashboard.md`

## Validation

```powershell
pytest -q
python -m uav_agentlab.cli experiment --task-dir tasks --mode standard --output-dir paper\experiments
python -m uav_agentlab.cli ablation --task-dir tasks --output-dir paper\experiments
python scripts\make_paper_docx.py
```

## Before Publishing

- Replace placeholder GitHub URLs.
- Add repository screenshots to README.
- Add a short demo GIF if available.
- Confirm license compatibility.
- Confirm no local secrets or private paths are committed.
