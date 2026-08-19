import { AdminPage } from "./pages/AdminPage";
import { LivePage } from "./pages/LivePage";

export function App() {
  const path = window.location.pathname;

  if (path.startsWith("/admin")) {
    return <AdminPage />;
  }

  return <LivePage />;
}
