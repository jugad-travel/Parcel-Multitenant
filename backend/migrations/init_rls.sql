-- Script SQL pour configurer Row-Level Security (RLS) sur PostgreSQL
-- Ce script configure l'isolation des données au niveau de la base de données

-- Fonction pour obtenir le tenant_id depuis le contexte (déjà créée dans database.py)
-- CREATE OR REPLACE FUNCTION get_current_tenant_id()
-- RETURNS TEXT AS $$
-- BEGIN
--     RETURN current_setting('app.current_tenant_id', true);
-- EXCEPTION
--     WHEN OTHERS THEN
--         RETURN NULL;
-- END;
-- $$ LANGUAGE plpgsql STABLE;

-- Activer RLS sur la table products
ALTER TABLE products ENABLE ROW LEVEL SECURITY;

-- Politique RLS pour products : les utilisateurs ne voient que les produits de leur tenant
CREATE POLICY products_tenant_isolation ON products
    FOR ALL
    USING (tenant_id = get_current_tenant_id())
    WITH CHECK (tenant_id = get_current_tenant_id());

-- Activer RLS sur la table product_recommendations
ALTER TABLE product_recommendations ENABLE ROW LEVEL SECURITY;

-- Politique RLS pour product_recommendations
CREATE POLICY recommendations_tenant_isolation ON product_recommendations
    FOR ALL
    USING (tenant_id = get_current_tenant_id())
    WITH CHECK (tenant_id = get_current_tenant_id());

-- Note: Les tables tenants et user_tenants peuvent avoir des politiques différentes
-- selon vos besoins de sécurité. Pour l'instant, on les laisse sans RLS
-- car elles sont gérées par l'application.

-- Index pour améliorer les performances des requêtes filtrées par tenant_id
CREATE INDEX IF NOT EXISTS idx_products_tenant_id ON products(tenant_id);
CREATE INDEX IF NOT EXISTS idx_products_tenant_category ON products(tenant_id, category);
CREATE INDEX IF NOT EXISTS idx_recommendations_tenant_id ON product_recommendations(tenant_id);
