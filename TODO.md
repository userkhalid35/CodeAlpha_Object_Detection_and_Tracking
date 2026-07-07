# TODO - Project review & fixes

## Step 1: Worker thread robustness
- [x] Add `is_recording` property to `InferenceWorker` (remove private access from controller)
- [x] Tighten mutex usage for recording start/stop and writer writes
- [x] Ensure stop/pause responsiveness and always emit `finished`


## Step 2: Controller robustness
- [x] Replace `worker._recording` usage with public API
- [x] Cap `log_cache` growth (default: last 50,000 entries)


## Step 3: Tracker config resilience
- [ ] Resolve `bytetrack.yaml` robustly or add fallback if missing


## Step 4: UI slider signal storm prevention
- [ ] Improve `ThresholdSlider.setValue()` to avoid extra emissions

## Step 5: Helpers robustness
- [ ] Safer directory creation in CSV export

## Step 6: Validation
- [x] `python -m py_compile` for all python files
- [ ] Manual run smoke test: open video, pause/resume, record, screenshot, export


