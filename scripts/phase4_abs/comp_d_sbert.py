"""C3 optional SBERT similarity (EXPERIMENTAL). Must run in .venv-1 (sentence-transformers), offline:
    set HF_HUB_OFFLINE=1 ; .venv-1\\Scripts\\python.exe -B scripts/phase4_abs/comp_d_sbert.py OUT_CSV
Model: sentence-transformers/all-MiniLM-L6-v2 (local cache; same encoder as the 19 Nov experiment). Outputs cosine
similarity of headline vs body lead and vs full body (truncated by the encoder at its maximum sequence length).
Semantic similarity is not distortion and not factual accuracy."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

import abs_common as A
from abs_components import lead_text

out = Path(sys.argv[1])
if out.exists():
    sys.exit("REFUSING: output exists")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from sentence_transformers import SentenceTransformer

u, _ = A.build_units(A.load_records(), "D")
m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
H = m.encode(list(u.headline), normalize_embeddings=True, batch_size=64)
L = m.encode([lead_text(b) for b in u.body], normalize_embeddings=True, batch_size=64)
B = m.encode(list(u.body), normalize_embeddings=True, batch_size=64)
df = pd.DataFrame({"input_group_id": u.input_group_id, "sbert_cos_headline_lead": np.sum(H * L, 1),
                   "sbert_cos_headline_body": np.sum(H * B, 1)})
with open(out, "x", encoding="utf-8", newline="") as fh:
    df.to_csv(fh, index=False)
print(f"wrote {len(df)} rows; max_seq_length={m.max_seq_length}")
