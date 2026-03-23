import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "@/contexts/AuthContext";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { AdminRoute } from "@/components/AdminRoute";
import { Dashboard } from "@/pages/Dashboard";
import { CanvasEngine } from "@/pages/CanvasEngine";
import { CanvasBuilder } from "@/pages/CanvasBuilder";
import { TemplateLibrary } from "@/pages/TemplateLibrary";
import { AdminUsers } from "@/pages/AdminUsers";
import { Login } from "@/pages/Login";
import { Toaster } from "@/components/ui/sonner";
import { ErrorBoundary } from "@/components/ErrorBoundary";

function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <div className="App">
          <BrowserRouter>
            <Routes>
              {/* Protected routes — creators must be logged in */}
              <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
              <Route path="/builder" element={<ProtectedRoute><CanvasBuilder /></ProtectedRoute>} />
              <Route path="/templates" element={<ProtectedRoute><TemplateLibrary /></ProtectedRoute>} />

              {/* Admin-only routes */}
              <Route path="/admin/users" element={<AdminRoute><AdminUsers /></AdminRoute>} />

              {/* Public routes — clients answer via shared link, no login needed */}
              <Route path="/canvas" element={<CanvasEngine />} />
              <Route path="/canvas/:canvasId" element={<CanvasEngine />} />

              {/* Auth routes — always accessible */}
              <Route path="/login" element={<Login />} />
            </Routes>
          </BrowserRouter>
          <Toaster />
        </div>
      </AuthProvider>
    </ErrorBoundary>
  );
}

export default App;
