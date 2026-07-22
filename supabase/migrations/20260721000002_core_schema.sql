CREATE TABLE businesses (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  owner_id uuid REFERENCES auth.users(id),
  plan text DEFAULT 'free',
  created_at timestamptz DEFAULT now()
);

CREATE TABLE users (
  id uuid PRIMARY KEY REFERENCES auth.users(id),
  business_id uuid REFERENCES businesses(id),
  role text CHECK (role IN ('owner', 'manager', 'employee')),
  email text,
  phone text
);

CREATE TABLE customers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  name text,
  phone text,
  segment text,
  lifetime_value numeric DEFAULT 0
);

CREATE TABLE products (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  name text NOT NULL,
  sku text,
  stock_qty integer DEFAULT 0,
  reorder_level integer DEFAULT 5,
  unit_cost numeric
);

CREATE TABLE orders (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  customer_id uuid REFERENCES customers(id),
  source text,
  status text,
  total numeric,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE order_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  order_id uuid REFERENCES orders(id),
  product_id uuid REFERENCES products(id),
  qty integer,
  price numeric
);

CREATE TABLE payments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  order_id uuid REFERENCES orders(id),
  method text CHECK (method IN ('bkash', 'nagad', 'cash', 'card')),
  amount numeric,
  status text
);

CREATE TABLE ai_conversations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  user_id uuid REFERENCES users(id),
  agent text,
  messages_json jsonb,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE agent_memory (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  fact_text text,
  embedding_id text,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE audit_log (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id uuid REFERENCES businesses(id),
  actor text,
  action text,
  details_json jsonb,
  created_at timestamptz DEFAULT now()
);
