
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, NotFoundError


def explain_error(exc: Exception, emb_model: str) -> str:
    """Подсказка по типичным проблемам локального Ollama."""
    if isinstance(exc, APIConnectionError):
        return ("Не удалось подключиться к Ollama. Проверьте, что сервер запущен "
                "('ollama serve' или приложение Ollama) и что LLM_BASE_URL в .env "
                "указывает на http://localhost:11434/v1.")
    if isinstance(exc, NotFoundError):
        return (f"Модель '{emb_model}' не найдена в Ollama. Скачайте её командой:\n"
                f"    ollama pull {emb_model}")
    text = str(exc)
    if "embeddings" in text.lower() or "embed" in text.lower():
        return ("Похоже, выбранная модель не поддерживает эмбеддинги. Укажите в .env "
                "специальную модель эмбеддингов, например EMBEDDING_MODEL=bge-m3 "
                "(предварительно: ollama pull bge-m3).")
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description="Построение индекса эмбеддингов (RAG)")
    parser.add_argument("--corpus", default="corpus.json", help="файл корпуса")
    parser.add_argument("--out", default="index.json", help="файл индекса")
    parser.add_argument("--batch-size", type=int, default=8,
                        help="сколько текстов отправлять одним запросом")
    args = parser.parse_args()

    load_dotenv()
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
    api_key = os.getenv("LLM_API_KEY", "ollama")
    emb_model = os.getenv("EMBEDDING_MODEL", "bge-m3")
    doc_prefix = os.getenv("DOCUMENT_PREFIX", "")

    corpus_path = Path(args.corpus)
    if not corpus_path.exists():
        sys.exit(f"Файл корпуса не найден: {corpus_path}")
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    if not isinstance(corpus, list) or not corpus:
        sys.exit("Корпус должен быть непустым списком записей.")


    ids = [r["id"] for r in corpus]
    if len(ids) != len(set(ids)):
        sys.exit("В корпусе есть повторяющиеся id — исправьте corpus.json.")
    for r in corpus:
        if not str(r.get("text", "")).strip() or not str(r.get("source", "")).strip():
            sys.exit(f"У записи {r.get('id')} пустой text или source.")

    print(f"Корпус: {corpus_path} ({len(corpus)} фрагментов)")
    print(f"Модель эмбеддингов: {emb_model}  (API: {base_url})")
    if doc_prefix:
        print(f"Префикс документа: {doc_prefix!r}")

    client = OpenAI(base_url=base_url, api_key=api_key)
    vectors: list = [None] * len(corpus)

    for start in range(0, len(corpus), args.batch_size):
        batch = corpus[start:start + args.batch_size]
        texts = [doc_prefix + r["text"] for r in batch]
        try:
            resp = client.embeddings.create(model=emb_model, input=texts)
        except Exception as exc:  # noqa: BLE001
            sys.exit("Ошибка запроса эмбеддингов:\n" + explain_error(exc, emb_model))

        for item in resp.data:
            vectors[start + item.index] = item.embedding
        done = min(start + args.batch_size, len(corpus))
        print(f"  обработлено {done}/{len(corpus)} фрагментов")

    if any(v is None for v in vectors):
        sys.exit("Не для всех фрагментов получены векторы — индекс не сохранён.")

    records = [
        {"id": r["id"], "text": r["text"], "source": r["source"], "embedding": v}
        for r, v in zip(corpus, vectors)
    ]


    dimensions = {len(r["embedding"]) for r in records}
    if len(dimensions) != 1 or 0 in dimensions:
        sys.exit(f"Проблема с векторами: встретились размерности {dimensions}")

    out_path = Path(args.out)
    out_path.write_text(json.dumps(records, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(f"\nГотово: {out_path}")
    print(f"  записей: {len(records)} (в корпусе {len(corpus)})")
    print(f"  размерность векторов: {dimensions}")
    print(f"  пример: id={records[0]['id']}, первые 3 координаты = "
          f"{[round(x, 4) for x in records[0]['embedding'][:3]]}")


if __name__ == "__main__":
    main()
