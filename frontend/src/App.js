import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { CanvasEngine } from "@/pages/CanvasEngine";
import { Toaster } from "@/components/ui/sonner";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<CanvasEngine />} />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default App;