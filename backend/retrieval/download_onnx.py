
from huggingface_hub import snapshot_download
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_DIR = BASE_DIR / "models" / "minilm_onnx"

snapshot_download(
    repo_id="sentence-transformers/all-MiniLM-L6-v2",
    local_dir=str(MODEL_DIR),
    allow_patterns=[
        "onnx/model.onnx",
        "tokenizer.json",
        "tokenizer_config.json",
        "config.json",
        "special_tokens_map.json"
    ]
)

print("Model downloaded successfully")
print("Model directory:", MODEL_DIR)
