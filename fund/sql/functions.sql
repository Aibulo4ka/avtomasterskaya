-- =======================================================================
--  АИС «Автомастерская» — функции (2 шт)
-- =======================================================================

-- -----------------------------------------------------------------------
-- 1. order_status(p_zakaz_id BIGINT) → TEXT
--    Возвращает статус заказа:
--      'В работе'              — realnaya_data IS NULL AND planovaya_data >= CURRENT_DATE
--      'Просрочен'             — realnaya_data IS NULL AND planovaya_data < CURRENT_DATE
--      'Завершён в срок'       — realnaya_data <= planovaya_data
--      'Завершён с задержкой'  — realnaya_data > planovaya_data
-- -----------------------------------------------------------------------
DROP FUNCTION IF EXISTS order_status(INTEGER);
DROP FUNCTION IF EXISTS order_status(BIGINT);

CREATE OR REPLACE FUNCTION order_status(p_zakaz_id BIGINT)
RETURNS TEXT
LANGUAGE plpgsql
AS $$
DECLARE
    v_realnaya   DATE;
    v_planovaya  DATE;
BEGIN
    SELECT realnaya_data, planovaya_data
      INTO v_realnaya, v_planovaya
      FROM zakaz
     WHERE id = p_zakaz_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Заказ с id=% не найден', p_zakaz_id;
    END IF;

    IF v_realnaya IS NULL THEN
        IF v_planovaya < CURRENT_DATE THEN
            RETURN 'Просрочен';
        ELSE
            RETURN 'В работе';
        END IF;
    ELSIF v_realnaya > v_planovaya THEN
        RETURN 'Завершён с задержкой';
    ELSE
        RETURN 'Завершён в срок';
    END IF;
END;
$$;

COMMENT ON FUNCTION order_status(BIGINT) IS
'Возвращает статус заказа по его id: В работе / Просрочен / Завершён в срок / Завершён с задержкой';


-- -----------------------------------------------------------------------
-- 2. mechanic_revenue(p_mekhanik_id INTEGER, p_start DATE, p_end DATE)
--    Возвращает суммарную выручку, количество закрытых заказов
--    и средний чек механика за указанный период.
-- -----------------------------------------------------------------------
DROP FUNCTION IF EXISTS mechanic_revenue(INTEGER, DATE, DATE);

CREATE OR REPLACE FUNCTION mechanic_revenue(
    p_mekhanik_id INTEGER,
    p_start       DATE,
    p_end         DATE
)
RETURNS TABLE (
    revenue       NUMERIC,
    closed_count  INTEGER,
    avg_check     NUMERIC
)
LANGUAGE plpgsql
AS $$
BEGIN
    SELECT
        COALESCE(SUM(stoimost), 0),
        COUNT(realnaya_data)::INTEGER,
        COALESCE(AVG(stoimost) FILTER (WHERE realnaya_data IS NOT NULL), 0)::NUMERIC(12,2)
      INTO revenue, closed_count, avg_check
      FROM zakaz
     WHERE avtomekhanik_id = p_mekhanik_id
       AND data_vydachi BETWEEN p_start AND p_end;

    RETURN NEXT;
END;
$$;

COMMENT ON FUNCTION mechanic_revenue(INTEGER, DATE, DATE) IS
'Возвращает выручку, кол-во закрытых заказов и средний чек механика за период';
