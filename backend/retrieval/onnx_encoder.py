
import numpy as np
import onnxruntime as ort

from pathlib import Path
from tokenizers import Tokenizer


BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_DIR = BASE_DIR / "models" / "minilm_onnx"


class ONNXEncoder:

    def __init__(self):

        self.tokenizer = Tokenizer.from_file(
            str(MODEL_DIR / "tokenizer.json")
        )

        self.tokenizer.enable_truncation(
            max_length=256
        )

        self.tokenizer.enable_padding()

        options = ort.SessionOptions()

        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1

        self.session = ort.InferenceSession(
            str(MODEL_DIR / "onnx" / "model.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"]
        )

        print("ONNX embedding model loaded")

    def encode(
        self,
        sentences,
        normalize_embeddings=True,
        **kwargs
    ):

        single_input = isinstance(sentences, str)

        if single_input:
            sentences = [sentences]

        encoded = self.tokenizer.encode_batch(
            sentences
        )

        inputs = {
            "input_ids": np.array(
                [item.ids for item in encoded],
                dtype=np.int64
            ),
            "attention_mask": np.array(
                [item.attention_mask for item in encoded],
                dtype=np.int64
            ),
            "token_type_ids": np.array(
                [item.type_ids for item in encoded],
                dtype=np.int64
            )
        }

        required_inputs = {
            item.name
            for item in self.session.get_inputs()
        }

        inputs = {
            key: value
            for key, value in inputs.items()
            if key in required_inputs
        }

        outputs = self.session.run(None, inputs)

        token_embeddings = outputs[0]

        attention_mask = inputs[
            "attention_mask"
        ][..., None]

        embeddings = (
            token_embeddings * attention_mask
        ).sum(axis=1)

        embeddings /= np.maximum(
            attention_mask.sum(axis=1),
            1e-9
        )

        if normalize_embeddings:

            norms = np.linalg.norm(
                embeddings,
                axis=1,
                keepdims=True
            )

            embeddings /= np.maximum(
                norms,
                1e-9
            )

        embeddings = embeddings.astype(
            np.float32
        )

        if single_input:
            return embeddings[0]

        return embeddings
