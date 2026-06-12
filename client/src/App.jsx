import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import AuthLayout from './components/layout/AuthLayout';
import MainLayout from './components/layout/MainLayout';
import ProtectedRoute from './components/layout/ProtectedRoute';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import Camera from './pages/Camera';
import AnalysisResult from './pages/AnalysisResult';
import Progress from './pages/Progress';
import Reports from './pages/Reports';

export default function App() {
  return (
    <BrowserRouter>
      <ThemeProvider>
        <AuthProvider>
          <Routes>
          <Route element={<AuthLayout />}>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
          </Route>

          <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/camera" element={<Camera />} />
            <Route path="/analysis/:id" element={<AnalysisResult />} />
            <Route path="/progress" element={<Progress />} />
            <Route path="/reports" element={<Reports />} />
          </Route>

          <Route path="*" element={<div className="flex min-h-screen items-center justify-center"><p className="text-xl text-gray-500 dark:text-gray-400">404 — Page not found</p></div>} />
        </Routes>
        </AuthProvider>
      </ThemeProvider>
    </BrowserRouter>
  );
}
