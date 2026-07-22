ALTER TABLE businesses ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_memory ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON customers
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON products
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON orders
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON payments
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON ai_conversations
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON agent_memory
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);

CREATE POLICY tenant_isolation ON audit_log
  USING (business_id = (auth.jwt() ->> 'business_id')::uuid);
