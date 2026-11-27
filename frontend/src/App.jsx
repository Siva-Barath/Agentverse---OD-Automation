import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AuthProvider, useAuth } from './hooks/useAuth'
import LoginPage from './pages/LoginPage'
import StudentDashboard from './pages/StudentDashboard'
import ApproverDashboard from './pages/ApproverDashboard'
import SubmitProof from './pages/SubmitProof'
import PassPage from './pages/PassPage'
import Layout from './components/Layout'

function ProtectedRoute({ children, roles }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />
  return children
}

function HomeRedirect() {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (user.role === 'student') return <Navigate to="/dashboard" replace />
  return <Navigate to="/approver" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Toaster
          position="top-right"
          toastOptions={{
            style: {
              background: '#1e293b',
              color: '#f1f5f9',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
            },
          }}
        />
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<HomeRedirect />} />
          <Route element={<Layout />}>
            <Route path="/dashboard" element={
              <ProtectedRoute roles={['student']}>
                <StudentDashboard />
              </ProtectedRoute>
            } />
            <Route path="/submit" element={
              <ProtectedRoute roles={['student']}>
                <SubmitProof />
              </ProtectedRoute>
            } />
            <Route path="/pass" element={
              <ProtectedRoute roles={['student']}>
                <PassPage />
              </ProtectedRoute>
            } />
            <Route path="/approver" element={
              <ProtectedRoute roles={['class_advisor', 'coordinator', 'hod', 'admin']}>
                <ApproverDashboard />
              </ProtectedRoute>
            } />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
