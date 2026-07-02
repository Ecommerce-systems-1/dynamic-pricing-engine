# Data Model — Dynamic Pricing Engine

```sql
CREATE TABLE IF NOT EXISTS products (id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, base_price REAL NOT NULL, stock INTEGER NOT NULL DEFAULT 0);
```
