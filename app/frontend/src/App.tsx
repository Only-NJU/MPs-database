import { Route, Routes } from "react-router-dom";
import { AppHeader } from "./components/AppHeader";
import DatasetPage from "./pages/DatasetPage";
import GuidesPage from "./pages/GuidesPage";
import HomePage from "./pages/HomePage";
import UploadPage from "./pages/UploadPage";
import "./layout.css";

export default function App() {
  return (
    <div className="layout">
      <AppHeader />
      <main className="main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/dataset" element={<DatasetPage />} />
          <Route path="/guides" element={<GuidesPage />} />
        </Routes>
      </main>
    </div>
  );
}
