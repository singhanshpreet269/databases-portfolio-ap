DROP TRIGGER IF EXISTS trg_machine_site_sync;
UPDATE machine SET site = (SELECT site FROM machine WHERE machine_id = 'cnc-01') WHERE machine_id = 'cnc-03';