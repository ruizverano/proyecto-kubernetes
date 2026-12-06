const express = require('express');
const cors = require('cors');
const { Pool } = require('pg');

const app = express();
const port = Number(process.env.PORT || 5000);

// Conexión a PostgreSQL. Host, puerto y nombre de la BD llegan desde un
// ConfigMap; usuario y contraseña desde un Secret (nunca en el código).
const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  port: Number(process.env.DB_PORT || 5432),
  database: process.env.DB_NAME || 'fintech',
  user: process.env.DB_USER || 'fintech',
  password: process.env.DB_PASSWORD,
  max: 5
});

let dbReady = false;

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function initializeDatabase() {
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    // Con varias réplicas de la API, solo una crea las tablas y los datos de ejemplo.
    await client.query('SELECT pg_advisory_xact_lock(424242)');

    await client.query(`
      CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        role TEXT DEFAULT 'user'
      )
    `);

    await client.query(`
      CREATE TABLE IF NOT EXISTS transactions (
        id SERIAL PRIMARY KEY,
        type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
        amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
        category TEXT NOT NULL,
        description TEXT,
        date TIMESTAMPTZ NOT NULL DEFAULT NOW()
      )
    `);

    const users = await client.query('SELECT COUNT(*)::int AS count FROM users');
    if (users.rows[0].count === 0) {
      await client.query(
        'INSERT INTO users (name, email, role) VALUES ($1, $2, $3)',
        ['Admin FinTech', 'admin@fintech.local', 'admin']
      );
    }

    const transactions = await client.query('SELECT COUNT(*)::int AS count FROM transactions');
    if (transactions.rows[0].count === 0) {
      const seedTransactions = [
        ['income', 3200, 'Salario', 'Ingreso mensual principal'],
        ['expense', 780, 'Alquiler', 'Pago mensual de oficina'],
        ['expense', 240, 'Servicios', 'Internet y electricidad'],
        ['income', 450, 'Venta', 'Servicio adicional cobrando']
      ];
      for (const row of seedTransactions) {
        await client.query(
          'INSERT INTO transactions (type, amount, category, description) VALUES ($1, $2, $3, $4)',
          row
        );
      }
    }

    await client.query('COMMIT');
  } catch (err) {
    await client.query('ROLLBACK').catch(() => {});
    throw err;
  } finally {
    client.release();
  }
}

// Reintenta hasta que PostgreSQL acepte conexiones.
async function connectWithRetry() {
  for (let attempt = 1; ; attempt += 1) {
    try {
      await initializeDatabase();
      dbReady = true;
      console.log(`Connected to PostgreSQL at ${pool.options.host}:${pool.options.port}`);
      return;
    } catch (err) {
      console.error(`PostgreSQL not ready (attempt ${attempt}): ${err.message}`);
      await sleep(Math.min(2000 * attempt, 10000));
    }
  }
}

app.use(cors());
app.use(express.json());

// Health: la API solo se declara lista si la base de datos responde.
app.get('/api/health', async (req, res) => {
  if (!dbReady) {
    return res.status(503).json({ status: 'starting', message: 'Database not ready' });
  }
  try {
    await pool.query('SELECT 1');
    res.json({ status: 'ok', message: 'FinTech API is running', database: 'up' });
  } catch (err) {
    res.status(503).json({ status: 'error', message: 'Database unreachable' });
  }
});

app.get('/api/transactions', async (req, res) => {
  try {
    const { rows } = await pool.query(
      `SELECT id, type, amount::float8 AS amount, category, description, date
         FROM transactions
        ORDER BY date DESC, id DESC`
    );
    res.json(rows);
  } catch (err) {
    res.status(500).json({ error: 'Unable to fetch transactions' });
  }
});

app.get('/api/summary', async (req, res) => {
  try {
    const { rows } = await pool.query(`
      SELECT
        COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0)::float8 AS income,
        COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0)::float8 AS expense,
        COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE -amount END), 0)::float8 AS balance
      FROM transactions
    `);
    const row = rows[0];
    res.json({
      income: Number(row.income || 0),
      expense: Number(row.expense || 0),
      balance: Number(row.balance || 0)
    });
  } catch (err) {
    res.status(500).json({ error: 'Unable to calculate summary' });
  }
});

app.post('/api/transactions', async (req, res) => {
  const { type, amount, category, description } = req.body;

  if (!type || !amount || !category) {
    return res.status(400).json({ error: 'type, amount and category are required' });
  }

  if (!['income', 'expense'].includes(type)) {
    return res.status(400).json({ error: 'type must be income or expense' });
  }

  const numericAmount = Number(amount);
  if (Number.isNaN(numericAmount) || numericAmount <= 0) {
    return res.status(400).json({ error: 'amount must be a positive number' });
  }

  try {
    const { rows } = await pool.query(
      `INSERT INTO transactions (type, amount, category, description)
       VALUES ($1, $2, $3, $4)
       RETURNING id, type, amount::float8 AS amount, category, description, date`,
      [type, numericAmount, category, description || '']
    );
    res.status(201).json(rows[0]);
  } catch (err) {
    res.status(500).json({ error: 'Unable to create transaction' });
  }
});

const server = app.listen(port, '0.0.0.0', () => {
  console.log(`FinTech backend listening on http://0.0.0.0:${port}`);
  connectWithRetry();
});

// Cierre ordenado cuando Kubernetes detiene el pod.
process.on('SIGTERM', () => {
  server.close(() => pool.end().then(() => process.exit(0)));
});
