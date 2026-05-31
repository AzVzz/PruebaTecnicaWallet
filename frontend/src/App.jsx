import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import PublicRoute from "./components/PublicRoute.jsx";
import { useAuth } from "./context/AuthContext.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Profile from "./pages/Profile.jsx";
import PaymentMethods from "./pages/PaymentMethods.jsx";
import PaymentMethodNew from "./pages/PaymentMethodNew.jsx";
import PaymentMethodDetail from "./pages/PaymentMethodDetail.jsx";

export default function App() {
  const { loading } = useAuth();
  if (loading) return <div className="center">Cargando…</div>;

  return (
    <Routes>
      <Route
        path="/login"
        element={
          <PublicRoute>
            <Login />
          </PublicRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicRoute>
            <Register />
          </PublicRoute>
        }
      />
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<Profile />} />
        <Route path="/payment-methods" element={<PaymentMethods />} />
        <Route path="/payment-methods/new" element={<PaymentMethodNew />} />
        <Route path="/payment-methods/:id" element={<PaymentMethodDetail />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
