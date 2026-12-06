import { useEffect, useState } from 'react';

const emptyForm = {
  type: 'income',
  amount: '',
  category: '',
  description: ''
};

export default function App() {
  const [summary, setSummary] = useState({ income: 0, expense: 0, balance: 0 });
  const [transactions, setTransactions] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchData = async () => {
    try {
      const [summaryRes, transactionsRes] = await Promise.all([
        fetch('/api/summary'),
        fetch('/api/transactions')
      ]);

      if (!summaryRes.ok || !transactionsRes.ok) {
        throw new Error('No se pudieron cargar los datos');
      }

      const summaryData = await summaryRes.json();
      const transactionsData = await transactionsRes.json();

      setSummary(summaryData);
      setTransactions(transactionsData);
      setLoading(false);
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((currentForm) => ({ ...currentForm, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    try {
      const response = await fetch('/api/transactions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...form,
          amount: Number(form.amount)
        })
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.error || 'Error al guardar la transacción');
      }

      setForm(emptyForm);
      await fetchData();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">FinTech Solutions</p>
          <h1>Dashboard financiero</h1>
        </div>
      </header>

      <main className="content">
        <section className="summary-grid">
          <div className="card income">
            <span>Ingresos</span>
            <strong>{summary.income.toFixed(2)} €</strong>
          </div>
          <div className="card expense">
            <span>Gastos</span>
            <strong>{summary.expense.toFixed(2)} €</strong>
          </div>
          <div className="card balance">
            <span>Balance</span>
            <strong>{summary.balance.toFixed(2)} €</strong>
          </div>
        </section>

        <section className="panel-grid">
          <form className="card form-card" onSubmit={handleSubmit}>
            <h2>Registrar movimiento</h2>

            <label>
              Tipo
              <select name="type" value={form.type} onChange={handleChange}>
                <option value="income">Ingreso</option>
                <option value="expense">Gasto</option>
              </select>
            </label>

            <label>
              Cantidad
              <input
                type="number"
                name="amount"
                min="0.01"
                step="0.01"
                placeholder="0.00"
                value={form.amount}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Categoría
              <input
                type="text"
                name="category"
                placeholder="Ej. Nómina, alquiler, software"
                value={form.category}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Descripción
              <input
                type="text"
                name="description"
                placeholder="Detalle opcional"
                value={form.description}
                onChange={handleChange}
              />
            </label>

            {error && <p className="error-message">{error}</p>}

            <button type="submit">Guardar movimiento</button>
          </form>

          <div className="card list-card">
            <h2>Últimos movimientos</h2>

            {loading ? (
              <p>Cargando...</p>
            ) : (
              <ul className="transaction-list">
                {transactions.length === 0 ? (
                  <li>No hay movimientos aún.</li>
                ) : (
                  transactions.map((transaction) => (
                    <li key={transaction.id} className={transaction.type === 'income' ? 'income-item' : 'expense-item'}>
                      <div>
                        <strong>{transaction.category}</strong>
                        <small>{transaction.description || 'Sin descripción'}</small>
                      </div>
                      <div className="amount-wrap">
                        <span>{transaction.type === 'income' ? '+' : '-'}{Number(transaction.amount).toFixed(2)} €</span>
                        <small>{new Date(transaction.date).toLocaleDateString()}</small>
                      </div>
                    </li>
                  ))
                )}
              </ul>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
