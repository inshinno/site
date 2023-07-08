def select_page(entries: list, entries_per_page: int, current_page: int):
    pages_num = int((len(entries) - 1) / entries_per_page) + 1

    if current_page < 1 or current_page > pages_num:
        return [], pages_num
    
    index = (current_page - 1) * entries_per_page
    entries = entries[index: index + entries_per_page]
    return entries, pages_num
