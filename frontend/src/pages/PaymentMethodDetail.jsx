import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api, { getErrorMessage } from "../api/client.js";

const TYPE_LABELS = {
  card: "Tarjeta",
  bank_account: "Cuenta bancaria",
  clabe: "CLABE",
  other: "Otro",
};

export default function PaymentMethodDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [pm, setPm] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [working, setWorking] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get(`/payment-methods/${id}`);
      setPm(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const toggleStatus = async () => {
    setWorking(true);
    setError("");
    try {
      const next = pm.status === "active" ? "inactive" : "active";
      const res = await api.patch(`/payment-methods/${id}/status`, { status: next });
      setPm(res.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setWorking(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("¿Eliminar este método de pago? Esta acción no se puede deshacer.")) return;
    setWorking(true);
    setError("");
    try {
      await api.delete(`/payment-methods/${id}`);
      navigate("/payment-methods");
    } catch (err) {
      setError(getErrorMessage(err));
      setWorking(false);
    }
  };

  if (loading) return <div className="card">Cargando…</div>;
  if (!pm) return <div className="card"><p className="error">{error}</p></div>;

  return (
    <div className="card">
      <h1>{pm.alias}</h1>
      <dl className="details">
        <dt>Tipo</dt>
        <dd>{TYPE_LABELS[pm.type]}</dd>
        <dt>Institución</dt>
        <dd>{pm.institution}</dd>
        <dt>Identificador</dt>
        <dd className="mono">{pm.identifier_masked}</dd>
        <dt>Moneda</dt>
        <dd>{pm.currency}</dd>
        <dt>Estatus</dt>
        <dd>
          <span className={`badge badge-${pm.status}`}>
            {pm.status === "active" ? "Activo" : "Inactivo"}
          </span>
        </dd>
      </dl>
      {error && <p className="error">{error}</p>}
      <div className="form-actions">
        <button className="btn-secondary" onClick={() => navigate("/payment-methods")}>
          Volver
        </button>
        <button onClick={toggleStatus} disabled={working}>
          {pm.status === "active" ? "Desactivar" : "Activar"}
        </button>
        <button className="btn-danger" onClick={handleDelete} disabled={working}>
          Eliminar
        </button>
      </div>
    </div>
  );
}
