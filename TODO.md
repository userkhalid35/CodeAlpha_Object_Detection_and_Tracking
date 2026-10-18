# TODO - Project Review & Fixes

## Step 1: Worker Thread Robustness
- [x] Add `is_recording` property to `InferenceWorker` (remove private access from controller)
- [x] Tighten mutex usage for recording start/stop and writer writes
- [x] Ensure stop/pause responsiveness and always emit `finished`
- [x] Guarantee `_cap` and `_record_writer` are safely released in `finally`
- [x] Add DirectShow (`CAP_DSHOW`) fallback for reliable Windows webcam capture

## Step 2: Controller Robustness
- [x] Replace `worker._recording` usage with public API
- [x] Cap `log_cache` growth (default: last 50,000 entries)
- [x] Anchor settings, screenshots, and output paths to `PROJECT_ROOT`
- [x] Resolve `default_weights` relative to repo root
- [x] Prevent initial slider signal storm during settings load

## Step 3: Tracker Config Resilience
- [x] Resolve `bytetrack.yaml` robustly from package directory with fallback
- [x] Auto-detect hardware acceleration (CUDA GPU vs. CPU fallback)
- [x] Standardize default model weights to `yolov8n.pt`

## Step 4: UI Slider Signal Storm Prevention
- [x] Improve `ThresholdSlider.setValue()` with `block_signals` support
- [x] Synchronize spinbox and slider programmatically with single event emission

## Step 5: Helpers Robustness
- [x] Safe parent directory creation in CSV export (`Path.resolve().parent.mkdir`)
- [x] Safe screenshot directory creation and `pixmap.save()` validation with `IOError`

## Step 6: Validation & Packaging
- [x] `python -m py_compile` for all Python modules
- [x] Automated one-click Windows launcher (`run.bat` & `setup_and_run.bat`)
- [x] Verified headless imports and ByteTrack initialization
