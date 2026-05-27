-- =======================================================================
--  АИС «Автомастерская» — триггеры (3 шт)
-- =======================================================================

-- -----------------------------------------------------------------------
-- 1. Архивация zakaz
--    При UPDATE/DELETE копируем СТАРЫЕ значения в zakaz_archive.
-- -----------------------------------------------------------------------
CREATE OR REPLACE FUNCTION zakaz_archive_trg()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO zakaz_archive (
        zakaz_id, avtomobil_id, avtomekhanik_id, vid_rabot_id,
        stoimost, data_vydachi, planovaya_data, realnaya_data,
        operation, changed_at, changed_by
    ) VALUES (
        OLD.id, OLD.avtomobil_id, OLD.avtomekhanik_id, OLD.vid_rabot_id,
        OLD.stoimost, OLD.data_vydachi, OLD.planovaya_data, OLD.realnaya_data,
        TG_OP, NOW(), current_user
    );

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_zakaz_archive ON zakaz;
CREATE TRIGGER trg_zakaz_archive
    BEFORE UPDATE OR DELETE ON zakaz
    FOR EACH ROW
    EXECUTE FUNCTION zakaz_archive_trg();


-- -----------------------------------------------------------------------
-- 2. Запрет уменьшения стоимости заказа
--    При UPDATE zakaz: если NEW.stoimost < OLD.stoimost → RAISE EXCEPTION
-- -----------------------------------------------------------------------
CREATE OR REPLACE FUNCTION zakaz_no_decrease_cost()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.stoimost < OLD.stoimost THEN
        RAISE EXCEPTION
            'Уменьшение стоимости заказа (id=%) запрещено. Было: %, стало: %',
            OLD.id, OLD.stoimost, NEW.stoimost;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_zakaz_no_decrease_cost ON zakaz;
CREATE TRIGGER trg_zakaz_no_decrease_cost
    BEFORE UPDATE OF stoimost ON zakaz
    FOR EACH ROW
    WHEN (OLD.stoimost IS DISTINCT FROM NEW.stoimost)
    EXECUTE FUNCTION zakaz_no_decrease_cost();


-- -----------------------------------------------------------------------
-- 3. Ограничение загрузки механика
--    При INSERT zakaz: если у механика уже ≥ 10 открытых заказов
--    (realnaya_data IS NULL) → RAISE EXCEPTION
-- -----------------------------------------------------------------------
CREATE OR REPLACE FUNCTION zakaz_check_workload()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_open_count INTEGER;
BEGIN
    SELECT COUNT(*)
      INTO v_open_count
      FROM zakaz
     WHERE avtomekhanik_id = NEW.avtomekhanik_id
       AND realnaya_data IS NULL;

    IF v_open_count >= 10 THEN
        RAISE EXCEPTION
            'Механик (id=%) уже имеет % открытых заказов. Лимит: 10.',
            NEW.avtomekhanik_id, v_open_count;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_zakaz_check_workload ON zakaz;
CREATE TRIGGER trg_zakaz_check_workload
    BEFORE INSERT ON zakaz
    FOR EACH ROW
    EXECUTE FUNCTION zakaz_check_workload();
