import { Navigate, Route, Routes } from "react-router-dom";
import { Shell } from "./components/Shell";
import { TodayPage } from "./pages/Today";
import { SignalsPage } from "./pages/Signals";
import { LedgerPage } from "./pages/Ledger";
import { ScenariosPage } from "./pages/Scenarios";
import { TapePage } from "./pages/Tape";
import { ResearchPage } from "./pages/Research";
import { OpsPage } from "./pages/Ops";
import { MuskXPage } from "./pages/MuskX";
import { UniversePage } from "./pages/Universe";

export default function App() {
  return (
    <Shell>
      <Routes>
        <Route path="/" element={<TodayPage />} />
        <Route path="/signals" element={<SignalsPage />} />
        <Route path="/ledger" element={<LedgerPage />} />
        <Route path="/scenarios" element={<ScenariosPage />} />
        <Route path="/tape" element={<TapePage />} />
        <Route path="/research" element={<ResearchPage />} />
        <Route path="/ops" element={<OpsPage />} />
        <Route path="/x" element={<MuskXPage />} />
        <Route path="/universe" element={<UniversePage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Shell>
  );
}
