r"""Сверка списков Viralex без сетевых запросов, авторизации и записи.

На двух открытых страницах #catalog и #video после полной загрузки собери
общий JSON-массив строк вида [путь, название]. В авторизованном браузере
можно читать видимые карточки через page.evaluate со следующим выражением:

  [...document.querySelectorAll('[data-go]')].filter(e => e.getClientRects().length &&
    /^(catalog|video)\/[0-9]+$/.test(e.dataset.go)).map(e =>
    [e.dataset.go, e.innerText.split('\n')[e.dataset.go.startsWith('catalog/') ? 2 : 1]])

Убедись, что списки полны и разметка не изменилась. Передай объединённый
массив через stdin в python3 scripts/compare.py. Только названия и пути.
Коды 0 — совпадение, 1 — отличия, 2 — недостаточно данных. Новое название
проверяй на странице. Изменения текста при прежнем заголовке ищи вручную.
"""
import json
import re
import sys
import unicodedata

BASE = {'catalog/1': 'МУЛЬТИК С ГЕРОЕМ',
 'catalog/10': 'ХЬЮМАНИЗАТОР',
 'catalog/11': 'РОЛИК С АВАТАРОМ',
 'catalog/2': 'УЧЕБНЫЙ МУЛЬТИК',
 'catalog/3': 'СЦЕНАРИЙ ПО ЗАЛЕТЕВШЕМУ РОЛИКУ',
 'catalog/4': 'АВТОР ДЗЕНА',
 'catalog/6': 'EASY VIBE: ВАЙБ-КОДИНГ ГОЛОСОМ',
 'catalog/7': 'VIBE PROJECT: ПОРЯДОК В ПРОЕКТЕ И НОВЫЙ ПРОЕКТ',
 'catalog/8': '10 ПРОМПТОВ ДЛЯ ВАЙБКОДИНГА',
 'catalog/9': 'ЧТО СНЯТЬ СЕГОДНЯ?',
 'video/1': 'Вайб-кодинг · Теория 1. Вайб-кодинг: новая схема создания продуктов',
 'video/10': 'Упрощённый вайб-кодинг: как думать проще, делать проще, а результат получать выше',
 'video/11': 'Сложный вайб-кодинг: архитектура, серверы и нагрузки',
 'video/12': 'Создаём сайт, приложение, CRM: вход, оплата, письма, сервер и Telegram-бот',
 'video/4': 'Вайб-кодинг · Практика 1. Рабочее место и первый сайт за вечер',
 'video/8': 'Связка · Контент-завод и Viralex агент'}


def normalize(title):
    return " ".join(unicodedata.normalize("NFC", title).casefold().split())


def compare(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError
    seen = {}
    for pair in rows:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError
        path, title = pair
        if not isinstance(path, str) or not re.fullmatch(r"(catalog|video)/[0-9]{1,12}", path):
            raise ValueError
        if isinstance(title, str):
            title = title.replace('\u00a0', ' ').replace('\u202f', ' ')
        if not isinstance(title, str) or not title.isprintable() or not 1 <= len(title.strip()) <= 500:
            raise ValueError
        if path in seen and normalize(seen[path]) != normalize(title):
            raise ValueError
        seen[path] = title
    if {p.split('/')[0] for p in seen} != {'catalog', 'video'}:
        raise ValueError
    for group in ('catalog/', 'video/'):
        known = {p for p in BASE if p.startswith(group)}
        if len(known.intersection(seen)) * 2 < len(known):
            raise ValueError
    return {'новые': sorted(seen.keys() - BASE.keys()),
            'проверить отсутствие': sorted(BASE.keys() - seen.keys()),
            'другое название': sorted(p for p in seen.keys() & BASE.keys()
                                     if normalize(seen[p]) != normalize(BASE[p]))}


if __name__ == '__main__':
    try:
        raw = sys.stdin.buffer.read(1000001)
        if len(raw) > 1000000:
            raise ValueError
        delta = compare(json.loads(raw))
    except (ValueError, RecursionError):
        print('Неполные или некорректные данные. Проверьте оба списка вручную.', file=sys.stderr)
        sys.exit(2)
    print(json.dumps(delta, ensure_ascii=False))
    sys.exit(int(any(delta.values())))
