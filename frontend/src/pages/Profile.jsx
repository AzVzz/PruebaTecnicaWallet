import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Profile() {
  const { user } = useAuth();

  return (
    <div className="card">
      <h1>Perfil</h1>
      <dl className="details">
        <dt>Nombre</dt>
        <dd>{user.full_name}</dd>
        <dt>Correo</dt>
        <dd>{user.email}</dd>
        <dt>Miembro desde</dt>
        <dd>{new Date(user.created_at).toLocaleDateString()}</dd>
      </dl>
      <Link className="btn" to="/payment-methods">
        Ver mis métodos de pago
      </Link>
    </div>
  );
}
