# Третья смена

Сайт об автоматизации бизнеса, показанной через кейсы. Обычные HTML, CSS и JavaScript, сборка не нужна.

Посмотреть у себя: `python3 -m http.server` в этой папке, затем открыть http://localhost:8000.

- `index.html`: тексты главной и четырёх кейсов
- `style.css`, `app.js`: оформление и поведение
- `img/`: 3D-иллюстрации, папка `night` содержит кадры первого экрана от вечера до утра
- `source/night3d.py`: свет и сцена ночного стола для Blender (пакет `bpy`), предметы берёт из `source/work3d.py`; `source/night2webp.py` переводит рендеры из папки `renders` в WebP
- `fonts/`: Geologica и Golos Text, лицензия SIL Open Font License 1.1

Обратная связь: https://t.me/Dburlaku
