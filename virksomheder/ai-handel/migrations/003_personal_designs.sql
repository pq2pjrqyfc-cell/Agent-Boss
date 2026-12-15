-- Personlige varer (15-12-2026): leveringstid til sletning, reklamationshold og sletningsmarkering.
ALTER TABLE orders ADD COLUMN delivered_at INTEGER;
ALTER TABLE customer_designs ADD COLUMN complaint_hold INTEGER NOT NULL DEFAULT 0 CHECK (complaint_hold IN (0,1));
ALTER TABLE customer_designs ADD COLUMN deleted_at INTEGER;
