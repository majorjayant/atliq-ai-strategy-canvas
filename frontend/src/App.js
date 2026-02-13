import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Dashboard } from "@/pages/Dashboard";
import { CanvasEngine } from "@/pages/CanvasEngine";
import { CanvasBuilder } from "@/pages/CanvasBuilder";
import { Toaster } from "@/components/ui/sonner";
import { ErrorBoundary } from "@/components/ErrorBoundary";

function App() {
  return (
    <ErrorBoundary>
      <div className="App">
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/builder" element={<CanvasBuilder />} />
            <Route path="/canvas" element={<CanvasEngine />} />
            <Route path="/canvas/:canvasId" element={<CanvasEngine />} />
          </Routes>
        </BrowserRouter>
        <Toaster />
      </div>
    </ErrorBoundary>
  );
}

export default App;