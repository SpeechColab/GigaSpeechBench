"""Transcribe a GigaSpeechBench module with Eliana-ASR and write the result JSON.

    pip install "eliana-asr==2.0.0" soundfile
    python third_party/eliana-asr/eliana_asr_runner.py \
        --data data/benchmark/Low-Resource-Languages/data/VNM/test --language VNM \
        --out third_party/eliana-asr/results/VNM_Eliana-ASR-2.0-vi.json

Each `<aid>.wav` in the WebDataset shards is cut into its reference segments (`begin_time`, `end_time`), and
every segment is transcribed on its own, offline, with greedy CTC decoding and no language model or prompt.
Segments shorter than 0.2 s are padded with silence to 0.2 s so that the encoder gets enough frames.
The output follows the "Input JSON Format" of the README and is scored with `run_ASR.sh` unchanged.
"""
import argparse
import io
import json
import tarfile
from pathlib import Path

import numpy as np
import soundfile as sf
from eliana_asr import ElianaASR

SAMPLE_RATE = 16000
MIN_SAMPLES = 3200   # 0.2 s


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True, help="folder with the module's test/*.tar shards")
    parser.add_argument("--language", default="VNM")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--model", default="nhathoangdev/Eliana-ASR-2.0-vi")
    parser.add_argument("--revision", default="7215286ed2d112a70132a7aff0bbd10c60111d8b")
    parser.add_argument("--device", default="cuda")
    args = parser.parse_args()

    asr = ElianaASR.from_pretrained(args.model, device=args.device, revision=args.revision)
    audios, waves = [], []
    for shard in sorted(args.data.glob("*.tar")):
        with tarfile.open(shard) as tar:
            members = {m.name: m for m in tar.getmembers()}
            for name in sorted(n for n in members if n.endswith(".json")):
                meta = json.load(tar.extractfile(members[name]))
                audio, rate = sf.read(io.BytesIO(tar.extractfile(members[name[:-5] + ".wav"]).read()), dtype="float32")
                if audio.ndim > 1:
                    audio = audio.mean(axis=1)
                if rate != SAMPLE_RATE:
                    raise SystemExit(f"{name}: expected 16 kHz audio, got {rate} Hz")
                segments = []
                for seg in meta["segments"]:
                    piece = audio[round(float(seg["begin_time"]) * rate):round(float(seg["end_time"]) * rate)]
                    waves.append(np.ascontiguousarray(np.pad(piece, (0, max(0, MIN_SAMPLES - len(piece))))))
                    segments.append({"sid": seg["sid"], "begin_time": seg["begin_time"], "end_time": seg["end_time"]})
                audios.append({"aid": meta["aid"], "language": args.language, "segments": segments})
    texts = iter(asr.transcribe(waves, sample_rate=SAMPLE_RATE))
    for audio in audios:
        for seg in audio["segments"]:
            seg["text"] = next(texts)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"audios": audios}, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(audios)} recordings, {len(waves)} segments -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
