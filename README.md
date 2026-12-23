# Третья смена

Сайт об автоматизации бизнеса, показанной через кейсы. Обычные HTML, CSS и JavaScript, сборка не нужна.

Посмотреть у себя: `python3 -m http.server` в этой папке, затем открыть http://localhost:8000.

- `index.html`: тексты главной, шести кейсов, страниц о подходе и статей
- `style.css`, `app.js`: оформление и поведение
- адрес страницы записи на звонок вписывается в `CALL` в `app.js`
- `img/`: 3D-иллюстрации, папка `day` осталась от прежнего первого экрана, сейчас картинку рисует `app.js`
- `source/day3d.py`: свет и сцены для Blender (пакет `bpy`), предметы берёт из `source/work3d.py`; `source/day2webp.py` переводит рендеры из папки `renders` в WebP
- `fonts/`: Geologica и Golos Text, лицензия SIL Open Font License 1.1

Обратная связь: https://t.me/Dburlaku
