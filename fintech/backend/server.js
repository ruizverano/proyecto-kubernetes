const express = require('express');
const cors = require('cors');
const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3').verbose();

const app = express();
const port = process.env.PORT || 5000;
const dataDir = path.resolve(__dirname, 'data');
const dbPath = process.env.SQLITE_DB_PATH || path.join(dataDir, 'fintech.db');

fs.mkdirSync(dataDir, { recursive: true });

const db = new sqlite3.Database(dbPath, (err) => {
  if (err) {
    console.error('Error connecting to SQLite:', err.message);
    process.exit(1);
  }
  console.log(`Connected to SQLite database at ${dbPath}`);
});

function initializeDatabase() {
  db.serialize(() => {
    db.run(`
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        role TEXT DEFAULT 'user'
      )
    `);

    db.run(`
      CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
        amount REAL NOT NULL CHECK(amount > 0),
        category TEXT NOT NULL,
        description TEXT,
        date TEXT DEFAULT CURRENT_TIMESTAMP
      )
    `);

    db.get('SELECT COUNT(*) AS count FROM users', (err, result) => {
      if (err) {
        console.error('Error checking users:', err.message);
        return;
      }

      if (result.count === 0) {
        db.run(
          "INSERT INTO users (name, email, role) VALUES (?, ?, ?)",
          ['Admin FinTech', 'admin@fintech.local', 'admin'],
          (insertErr) => {
            if (insertErr) {
              console.error('Error seeding admin user:', insertErr.message);
            }
          }
        );
      }
    });

    db.get('SELECT COUNT(*) AS count FROM transactions', (err, result) => {
      if (err) {
        console.error('Error checking transactions:', err.message);
        return;
      }

      if (result.count === 0) {
        const seedTransactions = [
          ['income', 3200, 'Salario', 'Ingreso mensual principal'],
          ['expense', 780, 'Alquiler', 'Pago mensual de oficina'],
          ['expense', 240, 'Servicios', 'Internet y electricidad'],
          ['income', 450, 'Venta', 'Servicio adicional cobrando']
        ];

        const insertStmt = db.prepare(
          'INSERT INTO transactions (type, amount, category, description, date) VALUES (?, ?, ?, ?, datetime("now"))'
        );

        seedTransactions.forEach(([type, amount, category, description]) => {
          insertStmt.run(type, amount, category, description);
        });

        insertStmt.finalize();
      }
    });
  });
}

initializeDatabase();

app.use(cors());
app.use(express.json());

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'FinTech API is running' });
});

app.get('/api/transactions', (req, res) => {
  db.all(
    'SELECT id, type, amount, category, description, date FROM transactions ORDER BY date DESC',
    [],
    (err, rows) => {
      if (err) {
        return res.status(500).json({ error: 'Unable to fetch transactions' });
      }
      res.json(rows);
    }
  );
});

app.get('/api/summary', (req, res) => {
  db.get(
    `
      SELECT
        COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income,
        COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expense,
        COALESCE(
          SUM(CASE WHEN type = 'income' THEN amount ELSE -amount END),
          0
        ) AS balance
      FROM transactions
    `,
    [],
    (err, row) => {
      if (err) {
        return res.status(500).json({ error: 'Unable to calculate summary' });
      }

      res.json({
        income: Number(row.income || 0),
        expense: Number(row.expense || 0),
        balance: Number(row.balance || 0)
      });
    }
  );
});

app.post('/api/transactions', (req, res) => {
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

  const insertQuery = `
    INSERT INTO transactions (type, amount, category, description, date)
    VALUES (?, ?, ?, ?, datetime('now'))
  `;

  db.run(insertQuery, [type, numericAmount, category, description || ''], function (err) {
    if (err) {
      return res.status(500).json({ error: 'Unable to create transaction' });
    }

    db.get(
      'SELECT id, type, amount, category, description, date FROM transactions WHERE id = ?',
      [this.lastID],
      (dbErr, row) => {
        if (dbErr) {
          return res.status(500).json({ error: 'Transaction created but could not be fetched' });
        }
        res.status(201).json(row);
      }
    );
  });
});

app.listen(port, '0.0.0.0', () => {
  console.log(`FinTech backend listening on http://0.0.0.0:${port}`);
});
