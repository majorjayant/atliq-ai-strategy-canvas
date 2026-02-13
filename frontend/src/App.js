import "@/App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { CanvasEngine } from "@/pages/CanvasEngine";
import { CanvasBuilder } from "@/pages/CanvasBuilder";
import { Toaster } from "@/components/ui/sonner";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/builder" replace />} />
          <Route path="/builder" element={<CanvasBuilder />} />
          <Route path="/canvas" element={<CanvasEngine />} />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default App;