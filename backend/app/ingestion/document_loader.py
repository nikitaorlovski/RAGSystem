from pathlib import Path
from langchain_community.document_loaders import TextLoader


def load_document(path: str):
    suffix = Path(path).suffix.lower()

    if suffix not in {".txt", ".md"}:  # Поддерживаем и .txt, и .md
        raise ValueError(f"Unsupported file type: {suffix}")

    # Пытаемся загрузить с разными кодировками
    loaders = [
        lambda: TextLoader(path, encoding="utf-8"),
        lambda: TextLoader(path, encoding="utf-8-sig"),
        lambda: TextLoader(path, encoding="cp1251"),
        lambda: TextLoader(path, encoding="utf-16"),
    ]

    last_error = None

    for loader_factory in loaders:
        try:
            loader = loader_factory()
            docs = loader.load()
            for doc in docs:
                doc.metadata["source"] = path
            return docs
        except Exception as e:
            last_error = e

    raise RuntimeError(f"Не удалось прочитать файл {path}") from last_error
