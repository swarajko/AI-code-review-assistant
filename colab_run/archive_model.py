"""Create an uncompressed checkpoint archive for reliable CLI download."""

from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

source = Path("/content/ai_code_review_outputs/codebert-model")
archive = Path("/content/codebert-model.zip")
with ZipFile(archive, "w", compression=ZIP_STORED) as output:
    for path in source.iterdir():
        if path.is_file():
            output.write(path, arcname=path.name)
print(archive, archive.stat().st_size)
