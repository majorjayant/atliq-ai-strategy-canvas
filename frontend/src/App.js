import "@/App.css";
import React, { Suspense, lazy } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "@/contexts/AuthContext";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { AdminRoute } from "@/components/AdminRoute";
import { Toaster } from "@/components/ui/sonner";
import { ErrorBoundary } from "@/components/ErrorBoundary";

// Lazy-load pages for smaller initial bundle
const Dashboard = lazy(() => import("@/pages/Dashboard").then(m => ({ default: m.Dashboard })));
const CanvasEngine = lazy(() => import("@/pages/CanvasEngine").then(m => ({ default: m.CanvasEngine })));
const SpatialCanvas = lazy(() => import("@/pages/SpatialCanvas").then(m => ({ default: m.SpatialCanvas })));
const CanvasBuilder = lazy(() => import("@/pages/CanvasBuilder").then(m => ({ default: m.CanvasBuilder })));
const TemplateLibrary = lazy(() => import("@/pages/TemplateLibrary").then(m => ({ default: m.TemplateLibrary })));
const CanvasAnalytics = lazy(() => import("@/pages/CanvasAnalytics").then(m => ({ default: m.CanvasAnalytics })));
const CanvasCompare = lazy(() => import("@/pages/CanvasCompare").then(m => ({ default: m.CanvasCompare })));
const AdminUsers = lazy(() => import("@/pages/AdminUsers").then(m => ({ default: m.AdminUsers })));
const Login = lazy(() => import("@/pages/Login").then(m => ({ default: m.Login })));

const PageLoader = () => (
  <div className="min-h-screen bg-background flex items-center justify-center">
    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
  </div>
);

function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <div className="App">
          <BrowserRouter>
            <Suspense fallback={<PageLoader />}>
              <Routes>
                {/* Protected routes — creators must be logged in */}
                <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
                <Route path="/builder" element={<ProtectedRoute><CanvasBuilder /></ProtectedRoute>} />
                <Route path="/templates" element={<ProtectedRoute><TemplateLibrary /></ProtectedRoute>} />
                <Route path="/compare" element={<ProtectedRoute><CanvasCompare /></ProtectedRoute>} />

                {/* Admin-only routes */}
                <Route path="/admin/users" element={<AdminRoute><AdminUsers /></AdminRoute>} />

                {/* Public routes — clients answer via shared link, no login needed */}
                <Route path="/canvas" element={<CanvasEngine />} />
                <Route path="/canvas/:canvasId" element={<CanvasEngine />} />
                <Route path="/canvas/:canvasId/spatial" element={<SpatialCanvas />} />
                <Route path="/canvas/:canvasId/analytics" element={<CanvasAnalytics />} />

                {/* Auth routes — always accessible */}
                <Route path="/login" element={<Login />} />
              </Routes>
            </Suspense>
          </BrowserRouter>
          <Toaster />
        </div>
      </AuthProvider>
    </ErrorBoundary>
  );
}

export default App;
