"""Split the checkpoint archive into CLI-friendly chunks."""

from pathlib import Path

source = Path("/content/codebert-model.zip")
out = Path("/content/codebert_chunks")
out.mkdir(exist_ok=True)
chunk_size = 25 * 1024 * 1024
with source.open("rb") as stream:
    index = 0
    while True:
        data = stream.read(chunk_size)
        if not data:
            break
        (out / f"part-{index:03d}").write_bytes(data)
        index += 1
print(index, "chunks")
