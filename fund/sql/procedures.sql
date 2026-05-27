-- =======================================================================
--  АИС «Автомастерская» — процедуры (2 шт)
-- =======================================================================

-- -----------------------------------------------------------------------
-- 1. close_order(p_zakaz_id BIGINT, p_close_date DATE)
--    Закрывает заказ: устанавливает realnaya_data.
--    Проверки: заказ существует, ещё не закрыт, дата >= data_vydachi.
-- -----------------------------------------------------------------------
DROP PROCEDURE IF EXISTS close_order(INTEGER, DATE);
DROP PROCEDURE IF EXISTS close_order(BIGINT, DATE);

CREATE OR REPLACE PROCEDURE close_order(
    p_zakaz_id   BIGINT,
    p_close_date DATE
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_realnaya DATE;
    v_vydacha  DATE;
BEGIN
    SELECT realnaya_data, data_vydachi
      INTO v_realnaya, v_vydacha
      FROM zakaz
     WHERE id = p_zakaz_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Заказ с id=% не найден', p_zakaz_id;
    END IF;

    IF v_realnaya IS NOT NULL THEN
        RAISE EXCEPTION 'Заказ % уже закрыт (%)', p_zakaz_id, v_realnaya;
    END IF;

    IF p_close_date < v_vydacha THEN
        RAISE EXCEPTION 'Дата закрытия (%) раньше даты приёма (%)', p_close_date, v_vydacha;
    END IF;

    UPDATE zakaz
       SET realnaya_data = p_close_date
     WHERE id = p_zakaz_id;
END;
$$;

COMMENT ON PROCEDURE close_order(BIGINT, DATE) IS
'Закрывает заказ: устанавливает фактическую дату выдачи';


-- -----------------------------------------------------------------------
-- 2. generate_workload_report()
--    Очищает таблицу workload_report и заполняет актуальными данными
--    о загрузке каждого механика.
-- -----------------------------------------------------------------------
DROP PROCEDURE IF EXISTS generate_workload_report();

CREATE OR REPLACE PROCEDURE generate_workload_report()
LANGUAGE plpgsql
AS $$
BEGIN
    TRUNCATE workload_report;

    INSERT INTO workload_report (tabelnyy_nomer, fio, open_orders, completed_orders, overdue_orders, total_revenue)
    SELECT
        m.tabelnyy_nomer,
        m.fio,
        COUNT(*) FILTER (WHERE z.realnaya_data IS NULL)::INTEGER,
        COUNT(*) FILTER (WHERE z.realnaya_data IS NOT NULL)::INTEGER,
        COUNT(*) FILTER (WHERE z.realnaya_data > z.planovaya_data)::INTEGER,
        COALESCE(SUM(z.stoimost), 0)
    FROM avtomekhanik m
    LEFT JOIN zakaz z ON z.avtomekhanik_id = m.tabelnyy_nomer
    GROUP BY m.tabelnyy_nomer, m.fio;
END;
$$;

COMMENT ON PROCEDURE generate_workload_report() IS
'Заполняет таблицу workload_report актуальной статистикой по механикам';
