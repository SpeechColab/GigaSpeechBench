# Eliana-ASR (Vietnamese)

[Eliana-ASR-2.0-vi](https://huggingface.co/nhathoangdev/Eliana-ASR-2.0-vi) is an open Vietnamese speech recognition
model: 363M parameters, CTC, one set of weights for offline and 0.48 s streaming decoding, released under
CC BY-NC-SA 4.0. It is installed from PyPI as [`eliana-asr`](https://pypi.org/project/eliana-asr/).

## Run

```bash
pip install "eliana-asr==2.0.0" soundfile
python third_party/eliana-asr/eliana_asr_runner.py \
    --data data/benchmark/Low-Resource-Languages/data/VNM/test --language VNM \
    --out third_party/eliana-asr/results/VNM_Eliana-ASR-2.0-vi.json
```

- Model revision `7215286ed2d112a70132a7aff0bbd10c60111d8b`.
- Each reference segment is cut from its recording and transcribed on its own, offline.
- Decoding is greedy CTC, with no language model, prompt or hotwords. Segments shorter than 0.2 s are padded with silence to 0.2 s.
- The model writes lowercase text without punctuation and spells numbers out in words.

## Results (VNM)

Scored with `run_ASR.sh Low-Resource-Languages` unchanged, together with three published result files to check the setup:

| Model | WER (all segments) | WER (> 0.5 s) |
|:--|:--:|:--:|
| **Eliana-ASR-2.0-vi** | **8.84** | **8.79** |
| Chirp-3 | 9.68 | 9.63 |
| Azure | 11.00 | 10.95 |
| Qwen3-ASR-1.7B | 12.00 | 11.90 |

The three reference rows match the published leaderboard. The result file covers all 65 recordings and 15,996 segments.

Total transcription time on one RTX PRO 5000 (Blackwell) GPU was 31 s for 21.3 hours of audio (RTFx about 2,480).

## Training data and overlap check

The training data is listed on the [model card](https://huggingface.co/nhathoangdev/Eliana-ASR-2.0-vi).

- **What was not used:** no GigaSpeechBench audio or text was used in training.
- **What was used that could overlap:** the training set does include GigaSpeech 2 (Vietnamese) and other public corpora, some of them collected from YouTube.

Because GigaSpeechBench also comes from YouTube, every VNM reference segment was checked against every training transcript:

- **Exact sentence matches:** 21 of 15,680 segments (0.13%) match a training sentence exactly.
- **16-word matches:** 42 segments (0.27%) share a run of 16 consecutive words with a training transcript.
- **8-word matches:** these are more common (11% of segments). They are spread across unrelated corpora rather than tied to one source recording, which points to common phrasing rather than a shared video.

Removing the overlap changes little:

| Excluded | WER (> 0.5 s) | Scope |
|:--|:--:|:--|
| Nothing | 8.79 | all segments |
| The 42 segments | 8.82 | 15,638 segments |
| All 15 recordings that contain any such segment | 9.13 | 12,130 segments, 15.95 h |

We report the full-set result as the score and give these numbers for transparency.
