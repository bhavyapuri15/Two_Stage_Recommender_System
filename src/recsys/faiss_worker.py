"""Isolated macOS FAISS operation: deliberately imports neither PyTorch nor retrieval."""
import sys

import faiss
import numpy as np


def main():
    with np.load(sys.argv[1], allow_pickle=False) as payload:
        vectors, queries = payload['vectors'], payload['queries']
        k, batch_size = int(payload['k']), int(payload['batch_size'])
    faiss.omp_set_num_threads(1)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(np.ascontiguousarray(vectors, dtype=np.float32))
    values, positions = [], []
    for start in range(0, len(queries), batch_size):
        v, p = index.search(np.ascontiguousarray(queries[start:start+batch_size], dtype=np.float32), k)
        values.append(v); positions.append(p)
    np.savez(sys.argv[2], values=np.concatenate(values) if values else np.empty((0,k),np.float32),
             positions=np.concatenate(positions) if positions else np.empty((0,k),np.int64))


if __name__ == '__main__':
    main()
