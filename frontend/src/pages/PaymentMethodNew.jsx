import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { getErrorMessage } from "../api/client.js";

const TYPES = [
  { value: "card", label: "Tarjeta" },
  { value: "bank_account", label: "Cuenta bancaria" },
  { value: "clabe", label: "CLABE" },
  { value: "other", label: "Otro" },
];

export default function PaymentMethodNew() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    type: "card",
    alias: "",
    institution: "",
    currency: "MXN",
    identifier: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await api.post("/payment-methods", form);
      navigate("/payment-methods");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card">
      <h1>Nuevo método de pago</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Tipo
          <select value={form.type} onChange={update("type")}>
            {TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Alias
          <input value={form.alias} onChange={update("alias")} required maxLength={120} />
        </label>
        <label>
          Institución
          <input value={form.institution} onChange={update("institution")} required maxLength={120} />
        </label>
        <label>
          Moneda (ISO)
          <input value={form.currency} onChange={update("currency")} required maxLength={3} />
        </label>
        <label>
          Identificador (sensible)
          <input
            value={form.identifier}
            onChange={update("identifier")}
            required
            placeholder="Número de tarjeta / cuenta / CLABE"
          />
          <small className="muted">Se almacena cifrado y solo se mostrarán los últimos 4 dígitos.</small>
        </label>
        {error && <p className="error">{error}</p>}
        <div className="form-actions">
          <button type="button" className="btn-secondary" onClick={() => navigate(-1)}>
            Cancelar
          </button>
          <button type="submit" disabled={submitting}>
            {submitting ? "Guardando…" : "Guardar"}
          </button>
        </div>
      </form>
    </div>
  );
}
