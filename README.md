# Гайд по монстрам My Singing Monsters

Гайд для ребёнка на русском: все монстры, как их получить, где живут.
Сайт: https://ban-devso.github.io/msm-guide/ (GitHub Pages из корня ветки `main`).

## Структура

- `index.html` — готовый гайд, его отдаёт GitHub Pages
- `data/wiki/` — данные с вики (mysingingmonsters.fandom.com):
  - `pages/` — разметка страниц монстров
  - `ib/` — отрисованные инфобоксы (есть не для всех страниц)
  - `tpl/` — шаблоны-справочники (время выведения, комбинации, яйца)
  - `cls/` — страницы о классах монстров (для справки)
  - `rendered.json` — отрисованные комбинации и время выведения
  - `page_titles.txt` — список страниц
  - `data.json` — итоговые данные, из которых собирается гайд
- `tools/` — скрипты сборки и словари русских названий

## Пересобрать гайд из сохранённых данных

```sh
python3 tools/extract.py data/wiki            # data/wiki/data.json
python3 tools/build.py data/wiki index.html   # index.html
```

Оформление и логика страницы — в `tools/template.html`, русские названия —
в `tools/names_ru.py`, `tools/ru_dict.py`, `tools/deco_ru.py`.

## Обновить данные с вики

Запускать из `data/wiki`:

```sh
cd data/wiki
../../tools/cat.sh "Common Monsters" > common.txt   # то же для Rare/Epic Monsters
python3 ../../tools/fetch_wiki.py page_titles.txt pages
python3 ../../tools/render.py page_titles.txt rendered.json
python3 ../../tools/render_ib.py page_titles.txt ib
../../tools/wt.sh "Template:ZappingLookup" > tpl/ZappingLookup.wiki
```

Вики ограничивает частоту запросов (HTTP 429): при ошибках подождать
несколько минут и повторить, скрипты докачивают только недостающее.
Новым монстрам добавить русское прочтение в `tools/names_ru.py`.

## Опубликовать

```sh
git add -A && git commit -m "..." && git push
```

GitHub Pages обновится сам за минуту-две.
