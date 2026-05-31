import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

// Espejo de ProtectedRoute: si el usuario ya está autenticado, lo mantiene fuera de
// las páginas públicas (login/register) para que el botón de "atrás" no lo lleve ahí.
export default function PublicRoute({ children }) {
  const { user } = useAuth();
  if (user) return <Navigate to="/" replace />;
  return children;
}
