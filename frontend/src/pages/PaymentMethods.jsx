import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api, { getErrorMessage } from "../api/client.js";

const TYPE_LABELS = {
  card: "Tarjeta",
  bank_account: "Cuenta bancaria",
  clabe: "CLABE",
  other: "Otro",
};

const STATUS_LABELS = {
  active: "Activo",
  inactive: "Inactivo",
};

export default function PaymentMethods() {
  const [data, setData] = useState({ items: [], total: 0, page: 1, page_size: 10 });
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const params = { page, page_size: 10 };
      if (statusFilter) params.status = statusFilter;
      const res = await api.get("/payment-methods", { params });
      setData(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, statusFilter]);

  const totalPages = Math.max(1, Math.ceil(data.total / data.page_size));

  return (
    <div className="card">
      <div className="card-header">
        <h1>Métodos de pago</h1>
        <Link className="btn" to="/payment-methods/new">
          + Agregar
        </Link>
      </div>

      <div className="filters">
        <label>
          Estatus:
          <select value={statusFilter} onChange={(e) => { setPage(1); setStatusFilter(e.target.value); }}>
            <option value="">Todos</option>
            <option value="active">Activos</option>
            <option value="inactive">Inactivos</option>
          </select>
        </label>
      </div>

      {error && <p className="error">{error}</p>}
      {loading ? (
        <p>Cargando…</p>
      ) : data.items.length === 0 ? (
        <p className="muted">No tienes métodos de pago registrados.</p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Alias</th>
              <th>Tipo</th>
              <th>Institución</th>
              <th>Identificador</th>
              <th>Moneda</th>
              <th>Estatus</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((pm) => (
              <tr key={pm.id}>
                <td>{pm.alias}</td>
                <td>{TYPE_LABELS[pm.type]}</td>
                <td>{pm.institution}</td>
                <td className="mono">{pm.identifier_masked}</td>
                <td>{pm.currency}</td>
                <td>
                  <span className={`badge badge-${pm.status}`}>{STATUS_LABELS[pm.status]}</span>
                </td>
                <td>
                  <Link to={`/payment-methods/${pm.id}`}>Detalle</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {totalPages > 1 && (
        <div className="pagination">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)}>
            Anterior
          </button>
          <span>
            Página {page} de {totalPages}
          </span>
          <button disabled={page >= totalPages} onClick={() => setPage(page + 1)}>
            Siguiente
          </button>
        </div>
      )}
    </div>
  );
}
