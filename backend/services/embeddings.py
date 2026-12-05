import numpy as np
from fastembed import TextEmbedding

# Same model as before (all-MiniLM-L6-v2, 384 dimensions), but run through
# ONNX instead of PyTorch. Same kind of vectors, a fraction of the memory.
# Load the model only once.
_model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")


class _Encoder:
    """Keeps the old `model.encode(...)` call working in retriever.py."""

    def encode(self, texts):
        if isinstance(texts, str):
            return next(iter(_model.embed([texts])))
        return np.array(list(_model.embed(texts)))


model = _Encoder()


def generate_embeddings(chunks):
    return [vector.tolist() for vector in _model.embed(chunks)]