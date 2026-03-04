from langchain_core.documents import Document


def table_to_records(table, source: str):
    """
    Универсальный парсинг таблицы Docling.
    Таблица рассматривается как набор текстовых ячеек.
    """
    records = []

    # В Docling таблица = группа DocItem в children
    cells = getattr(table, "children", None)
    if not cells:
        return records

    for idx, cell in enumerate(cells):
        text = (cell.text or "").strip()
        if not text:
            continue

        records.append(
            Document(
                page_content=f"TABLE_CELL\n{text}",
                metadata={
                    "source": source,
                    "type": "table",
                    "cell_index": idx,
                    "page": cell.prov[0].page_no if cell.prov else None,
                },
            )
        )

    return records
