import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import InboxPage from './pages/InboxPage'
import ChatDetailPage from './pages/ChatDetailPage'
import SettingsPage from './pages/SettingsPage'
import StatusPage from './pages/StatusPage'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<InboxPage />} />
        <Route path="chat/:chatId" element={<ChatDetailPage />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="status" element={<StatusPage />} />
      </Route>
    </Routes>
  )
}

export default App
