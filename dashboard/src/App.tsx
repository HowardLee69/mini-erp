import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Sidebar } from './components/Sidebar'
import { HomePage } from './pages/HomePage'
import { CustomersPage } from './pages/CustomersPage'
import { OrdersPage } from './pages/OrdersPage'
import { OrderDetailPage } from './pages/OrderDetailPage'
import { ProductsPage } from './pages/ProductsPage'
import { AskPage } from './pages/AskPage'
import { ReconciliationPage } from './pages/ReconciliationPage'
import { ProductionPage } from './pages/ProductionPage'
import { ProductionDetailPage } from './pages/ProductionDetailPage'
import { LeadsPage } from './pages/LeadsPage'
import { SuppliersPage } from './pages/SuppliersPage'
import { CustomerDetailPage } from './pages/CustomerDetailPage'

const queryClient = new QueryClient()

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="app-shell">
          <Sidebar />
          <main className="main-content">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/customers" element={<CustomersPage />} />
              <Route path="/customers/:id" element={<CustomerDetailPage />} />
              <Route path="/orders" element={<OrdersPage />} />
              <Route path="/orders/:id" element={<OrderDetailPage />} />
              <Route path="/products" element={<ProductsPage />} />
              <Route path="/ask" element={<AskPage />} />
              <Route path="/reconciliation" element={<ReconciliationPage />} />
              <Route path="/production" element={<ProductionPage />} />
              <Route path="/production/:id" element={<ProductionDetailPage />} />
              <Route path="/leads" element={<LeadsPage />} />
              <Route path="/suppliers" element={<SuppliersPage />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App
