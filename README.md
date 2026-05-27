# АИС «Автомастерская». Вариант 6

Гаянов А.И., 221-365, курс «Язык SQL».

## Что внутри

| Файл / папка | Что это |
|---|---|
| `fund/models.py` | Модели: `VidRabot`, `Avtomobil`, `Avtomekhanik`, `Zakaz`, `ZakazArchive`, `WorkloadReport` |
| `fund/sql/functions.sql` | Функции: `order_status`, `mechanic_revenue` |
| `fund/sql/procedures.sql` | Процедуры: `close_order`, `generate_workload_report` |
| `fund/sql/triggers.sql` | 3 триггера: архивация заказов, запрет уменьшения стоимости, ограничение загрузки механика |
| `fund/sql/roles.sql` | 4 роли PG (`workshop_admin`, `workshop_manager`, `workshop_mechanic`, `workshop_accountant`), без SUPERUSER |
| `fund/management/commands/install_sql.py` | Применяет все SQL-файлы |
| `fund/management/commands/seed.py` | Заполняет таблицы тестовыми данными (500+ записей) |
| `fund/admin.py` | CRUD-интерфейс в Django Admin |
| `fund/views.py` + `templates/fund/` | Главная, функции/процедуры, архив, таблицы, загрузка механиков |

## Установка

Требуется: **Python >= 3.9**, **PostgreSQL >= 12**.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

createdb auto_workshop

python manage.py migrate
python manage.py install_sql
python manage.py seed --rows 500

DJANGO_SUPERUSER_USERNAME=admin DJANGO_SUPERUSER_EMAIL=admin@local DJANGO_SUPERUSER_PASSWORD=admin \
    python manage.py createsuperuser --noinput

python manage.py runserver
```

Открыть: http://localhost:8000/
Админка: http://localhost:8000/admin/ (`admin` / `admin`)

---

## Глава 1. Описание процедурных объектов

### 1.1 Функции (2 шт)

**1. `order_status(p_zakaz_id INTEGER) → TEXT`**

Возвращает статус заказа по его ID:
- `'В работе'` — realnaya_data IS NULL AND planovaya_data >= CURRENT_DATE
- `'Просрочен'` — realnaya_data IS NULL AND planovaya_data < CURRENT_DATE
- `'Завершён в срок'` — realnaya_data IS NOT NULL AND realnaya_data <= planovaya_data
- `'Завершён с задержкой'` — realnaya_data IS NOT NULL AND realnaya_data > planovaya_data

Если заказ не найден — RAISE EXCEPTION.

**2. `mechanic_revenue(p_mekhanik_id INTEGER, p_start DATE, p_end DATE) → TABLE(revenue, closed_count, avg_check)`**

Возвращает суммарную выручку, количество закрытых заказов и средний чек механика за указанный период (по data_vydachi).

### 1.2 Процедуры (2 шт)

**1. `close_order(p_zakaz_id INTEGER, p_close_date DATE)`**

Закрывает заказ — устанавливает realnaya_data. Проверки:
- Заказ существует
- Заказ ещё не закрыт (realnaya_data IS NULL)
- Дата закрытия >= даты приёма (data_vydachi)

При нарушении — RAISE EXCEPTION.

**2. `generate_workload_report()`**

Очищает таблицу `workload_report` и заполняет актуальной статистикой по каждому механику:
- tabelnyy_nomer, fio
- open_orders — количество открытых заказов
- completed_orders — количество завершённых
- overdue_orders — количество просроченных
- total_revenue — суммарная выручка

Можно вызывать многократно — каждый раз обновляет данные.

### 1.3 Триггеры (3 шт)

**1. `trg_zakaz_archive` — Архивация заказов**

Событие: BEFORE UPDATE OR DELETE на zakaz.
Действие: копирует СТАРЫЕ значения заказа в таблицу `zakaz_archive` (все поля + operation, changed_at, changed_by).

**2. `trg_zakaz_no_decrease_cost` — Запрет уменьшения стоимости**

Событие: BEFORE UPDATE OF stoimost на zakaz.
Действие: если NEW.stoimost < OLD.stoimost — RAISE EXCEPTION. Стоимость можно только увеличивать или оставлять без изменений.

**3. `trg_zakaz_check_workload` — Ограничение загрузки механика**

Событие: BEFORE INSERT на zakaz.
Действие: если у механика уже >= 10 открытых заказов (realnaya_data IS NULL) — RAISE EXCEPTION. Защищает от перегрузки сотрудников.

### 1.4 Роли PostgreSQL (4 шт, без SUPERUSER)

| Роль | Права |
|---|---|
| `workshop_admin` | ALL на все таблицы + EXECUTE на функции/процедуры |
| `workshop_manager` | SELECT на все + INSERT/UPDATE на zakaz, avtomobil + EXECUTE |
| `workshop_mechanic` | SELECT на zakaz, vid_rabot, avtomobil + EXECUTE на функции |
| `workshop_accountant` | SELECT на zakaz, vid_rabot + EXECUTE на функции |

---

## Глава 2. Тестирование

### 2.1 Тестирование функций

**order_status:**
```sql
-- Открытый заказ
SELECT order_status(2019);  -- 'В работе' или 'Просрочен'

-- Закрытый вовремя
SELECT order_status(2001);  -- 'Завершён в срок' или 'Завершён с задержкой'

-- Несуществующий заказ
SELECT order_status(99999);  -- ERROR: Заказ с id=99999 не найден
```

**mechanic_revenue:**
```sql
SELECT * FROM mechanic_revenue(1, '2024-01-01', '2026-12-31');
-- revenue | closed_count | avg_check
```

### 2.2 Тестирование процедур

**close_order:**
```sql
-- Найти открытый заказ
SELECT id FROM zakaz WHERE realnaya_data IS NULL LIMIT 1;

-- Закрыть
CALL close_order(2019, '2026-05-27');

-- Повторно закрыть — ошибка
CALL close_order(2019, '2026-05-27');  -- ERROR: Заказ 2019 уже закрыт

-- Некорректная дата — ошибка
CALL close_order(2001, '2020-01-01');  -- ERROR: Дата закрытия раньше даты приёма
```

**generate_workload_report:**
```sql
CALL generate_workload_report();
SELECT * FROM workload_report ORDER BY open_orders DESC LIMIT 10;
```

### 2.3 Тестирование триггеров

**Архивация:**
```sql
-- Изменить заказ → проверить архив
UPDATE zakaz SET stoimost = stoimost + 100 WHERE id = 2001;
SELECT * FROM zakaz_archive WHERE zakaz_id = 2001 ORDER BY changed_at DESC LIMIT 1;
-- operation = 'UPDATE', старая стоимость в архиве
```

**Запрет уменьшения стоимости:**
```sql
UPDATE zakaz SET stoimost = 100 WHERE id = 2001;
-- ERROR: Уменьшение стоимости заказа (id=2001) запрещено
```

**Ограничение загрузки:**
```sql
-- Создать 11-й открытый заказ механику с 10 открытыми
INSERT INTO zakaz(avtomobil_id, avtomekhanik_id, vid_rabot_id, stoimost, data_vydachi, planovaya_data)
VALUES (1, <mekh_id_with_10_open>, 1, 5000, '2026-05-27', '2026-06-01');
-- ERROR: Механик (id=...) уже имеет 10 открытых заказов. Лимит: 10.
```

### 2.4 Тестирование от роли не-суперпользователя

```bash
# Механик — может читать заказы
psql -d auto_workshop -U workshop_mechanic -c "SELECT order_status(2001);"
# → 'Завершён в срок'

# Механик — не может вставлять
psql -d auto_workshop -U workshop_mechanic -c "INSERT INTO zakaz(avtomobil_id, avtomekhanik_id, vid_rabot_id, stoimost, data_vydachi, planovaya_data) VALUES (1,1,1,1000,'2026-01-01','2026-01-15');"
# → ERROR: permission denied for table zakaz

# Менеджер — может закрыть заказ
psql -d auto_workshop -U workshop_manager -c "CALL close_order(2020, '2026-05-27');"

# Бухгалтер — не может изменить заказ
psql -d auto_workshop -U workshop_accountant -c "UPDATE zakaz SET stoimost = 9999 WHERE id = 2001;"
# → ERROR: permission denied for table zakaz
```

---

## ERD

Генерация:
```bash
python manage.py graph_models fund -o erd.png
```
