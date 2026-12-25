
import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, NotFoundError

BASE_SYSTEM = "Ты — помощник по машиностроению. Отвечай по-русски, кратко и по делу."
RAG_SYSTEM = (
    BASE_SYSTEM
    + " Отвечай только на основе приведённых фрагментов учебного пособия. "
    "Ссылайся на идентификаторы фрагментов в квадратных скобках, например [F05]. "
    "Если во фрагментах нет сведений для ответа, прямо скажи, каких данных не хватает, "
    "и не выдумывай числа."
)


def explain_error(exc: Exception, model: str) -> str:
    if isinstance(exc, APIConnectionError):
        return ("Не удалось подключиться к Ollama. Проверьте, что сервер запущен "
                "('ollama serve') и LLM_BASE_URL в .env верный.")
    if isinstance(exc, NotFoundError):
        return (f"Модель '{model}' не найдена. Скачайте её:\n    ollama pull {model}\n"
                "Для модели с Hugging Face первый запуск 'ollama run <имя>' сам "
                "скачает GGUF-файл.")
    text = str(exc)
    if "embeddings" in text.lower() or "embed" in text.lower():
        return ("Модель не поддерживает эмбеддинги. Для EMBEDDING_MODEL выберите "
                "специальную модель, например bge-m3 (ollama pull bge-m3).")
    return text


def cosine_similarities(matrix: np.ndarray, query: np.ndarray) -> np.ndarray:
    """Косинусное сходство вопроса с каждым фрагментом (полные значения)."""
    m_norm = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)
    q_norm = query / np.linalg.norm(query)
    return m_norm @ q_norm


def get_embedding(client: OpenAI, model: str, text: str) -> list:
    resp = client.embeddings.create(model=model, input=[text])
    return resp.data[0].embedding


def ask_llm(client: OpenAI, model: str, system: str, user: str,
            max_tokens: int, num_ctx: int):
    """Одно обращение к генератору. Возвращает (текст ответа, usage)."""
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0,          # одинаковые настройки для обоих обращений
        max_tokens=max_tokens,
        extra_body={"options": {"num_ctx": num_ctx}},  # контекст Ollama с запасом
    )
    msg = resp.choices[0].message
    text = (msg.content or "").strip()
    if not text:  # некоторые модели отдают рассуждение отдельно от ответа
        text = (getattr(msg, "reasoning", "") or "").strip()
    return text, resp.usage


def main() -> None:
    parser = argparse.ArgumentParser(description="RAG-вопрос по индексу (шаги 4–5)")
    parser.add_argument("--index", default="index.json", help="файл индекса")
    parser.add_argument("--topk", type=int, default=3, help="сколько фрагментов брать")
    parser.add_argument("--question", default=None,
                        help="вопрос без интерактивного ввода")
    parser.add_argument("--max-tokens", type=int, default=600,
                        help="лимит токенов ответа генератора")
    parser.add_argument("--num-ctx", type=int, default=8192,
                        help="размер контекста Ollama для генератора")
    parser.add_argument("--no-log", action="store_true",
                        help="не дописывать запуск в ask_log.md")
    args = parser.parse_args()

    load_dotenv()
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
    api_key = os.getenv("LLM_API_KEY", "ollama")
    llm_model = os.getenv("LLM_MODEL", "")
    emb_model = os.getenv("EMBEDDING_MODEL", "bge-m3")
    query_prefix = os.getenv("QUERY_PREFIX", "")
    if not llm_model:
        sys.exit("В .env не задана LLM_MODEL (имя генеративной модели в Ollama).")

    index_path = Path(args.index)
    if not index_path.exists():
        sys.exit(f"Индекс не найден: {index_path}. Сначала выполните "
                 f"python build_index.py (или укажите --index).")
    records = json.loads(index_path.read_text(encoding="utf-8"))
    matrix = np.array([r["embedding"] for r in records], dtype=np.float64)
    print(f"Индекс: {index_path} ({len(records)} фрагментов, "
          f"размерность {matrix.shape[1]})")
    print(f"Эмбеддинги: {emb_model} | Генератор: {llm_model}")

    question = args.question or input("\nВведите вопрос: ").strip()
    if not question:
        sys.exit("Пустой вопрос.")

    client = OpenAI(base_url=base_url, api_key=api_key)

    # --- Шаг 4: поиск ---
    try:
        q_vec = np.array(get_embedding(client, emb_model, query_prefix + question),
                         dtype=np.float64)
    except Exception as exc:  # noqa: BLE001
        sys.exit("Ошибка эмбеддинга вопроса:\n" + explain_error(exc, emb_model))
    if q_vec.shape[0] != matrix.shape[1]:
        sys.exit("Размерность вектора вопроса не совпадает с индексом. "
                 "Пересоберите индекс той же моделью эмбеддингов.")

    scores = cosine_similarities(matrix, q_vec)
    # Отбор по полным значениям, округление только при выводе.
    top = np.argsort(-scores)[:args.topk]
    fragments = [records[i] for i in top]

    lines = ["\n=== Найденные фрагменты (top-%d) ===" % args.topk]
    for rank, i in enumerate(top, 1):
        r = records[i]
        lines.append(f"\n#{rank}  id={r['id']}  оценка={scores[i]:.3f}")
        lines.append(f"Источник: {r['source']}")
        lines.append(f"Текст: {r['text']}")
    print("\n".join(lines))

    # --- Шаг 5: два независимых обращения к одной модели ---
    labelled = "\n\n".join(
        f'[{r["id"]}] (источник: {r["source"]})\n{r["text"]}' for r in fragments
    )
    rag_user = f"Фрагменты учебного пособия:\n\n{labelled}\n\nВопрос: {question}"

    print("\nЗапрос к модели «С RAG»...")
    try:
        answer_rag, usage_rag = ask_llm(client, llm_model, RAG_SYSTEM, rag_user,
                                        args.max_tokens, args.num_ctx)
        print("Запрос к модели «Без RAG»...")
        answer_plain, usage_plain = ask_llm(client, llm_model, BASE_SYSTEM, question,
                                            args.max_tokens, args.num_ctx)
    except Exception as exc:  # noqa: BLE001
        sys.exit("Ошибка обращения к генератору:\n" + explain_error(exc, llm_model))

    def fmt_usage(u) -> str:
        if u is None:
            return "токены: н/д"
        total = u.prompt_tokens + u.completion_tokens
        note = "  (!) превышен бюджет 4000" if total > 4000 else ""
        return (f"токены: запрос {u.prompt_tokens} + ответ {u.completion_tokens} "
                f"= {total}{note}")

    print("\n=== С RAG ===")
    print(answer_rag or "(пустой ответ)")
    print(f"[{fmt_usage(usage_rag)}]")
    print("\n=== Без RAG ===")
    print(answer_plain or "(пустой ответ)")
    print(f"[{fmt_usage(usage_plain)}]")

    # --- журнал для отчёта ---
    if not args.no_log:
        log_path = Path("ask_log.md")
        stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parts = [f"\n\n## {stamp} — {index_path.name}\n",
                 f"**Вопрос:** {question}\n",
                 "\n**Найденная тройка:**\n"]
        for rank, i in enumerate(top, 1):
            r = records[i]
            parts.append(f"\n{rank}. `{r['id']}` — {scores[i]:.3f} — {r['source']}\n")
            parts.append(f"   > {r['text'][:200]}…\n")
        parts.append(f"\n**С RAG** ({fmt_usage(usage_rag)}):\n\n{answer_rag}\n")
        parts.append(f"\n**Без RAG** ({fmt_usage(usage_plain)}):\n\n{answer_plain}\n")
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write("".join(parts))
        print(f"\nЗапуск дописан в {log_path} — удобно переносить в report.md.")


if __name__ == "__main__":
    main()
