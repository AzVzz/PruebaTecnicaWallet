import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">Wallet</div>
        <nav>
          <Link to="/">Perfil</Link>
          <Link to="/payment-methods">Métodos de pago</Link>
        </nav>
        <div className="navbar-right">
          <span className="user-email">{user?.email}</span>
          <button onClick={handleLogout}>Cerrar sesión</button>
        </div>
      </header>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
